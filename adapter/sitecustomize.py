"""Policymaker rerun adapter — observe-only instrumentation.

Loaded automatically by Python when this directory is on PYTHONPATH.
It patches the authors' llm_interface in memory only (their files are
never modified) to:

- count attempts, parse failures, missing keys and out-of-range raw
  values per call, and append one JSON line per call to the file named
  by the POLICYMAKER_CALL_LOG environment variable;
- capture token usage from the OpenAI-compatible response (the request
  sent is byte-identical to the authors': same model, messages,
  temperature and response_format);
- strip reasoning text (<think>...</think> blocks and any
  analysis-channel preamble) before parsing, per PLAN pin 5, counting
  how often stripping fired.

If anything here fails, the authors' code runs unpatched rather than
crashing: every patch step is best-effort.
"""

import json
import os
import re
import sys
import time

_LOG = os.environ.get("POLICYMAKER_CALL_LOG")
_STATE = {"patched": False}


def _emit(record):
    if not _LOG:
        return
    try:
        record.setdefault("ts", time.time())
        with open(_LOG, "a") as f:
            f.write(json.dumps(record) + "\n")
    except Exception:
        pass


_THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL)
# gpt-oss harmony leakage, if a server ever returns raw channels in content:
_ANALYSIS_RE = re.compile(
    r"^(?:<\|channel\|>analysis<\|message\|>.*?<\|end\|>)?\s*"
    r"(?:<\|channel\|>final<\|message\|>)?",
    re.DOTALL,
)


def _strip_reasoning(content):
    if not content:
        return content, False
    out = _THINK_RE.sub("", content)
    out2 = _ANALYSIS_RE.sub("", out, count=1)
    stripped = out2.strip()
    return stripped, (stripped != content.strip())


def _patch():
    if _STATE["patched"]:
        return True
    try:
        import llm_interface as li
    except Exception:
        return False

    orig_parse = li.LLMInterface._parse
    orig_call_openai = li.LLMInterface._call_openai

    def _parse_counted(self, text):
        rec = {"event": "parse", "ok": True}
        # Inspect the raw JSON the way the authors' parser will see it.
        try:
            start = text.find("{") if text else -1
            if start >= 0:
                data, _ = json.JSONDecoder().raw_decode(text[start:])
                if isinstance(data, dict):
                    if "shutdown_percentage" not in data:
                        rec["missing_shutdown"] = True
                    else:
                        v = data["shutdown_percentage"]
                        if isinstance(v, (int, float)) and not (0 <= v <= 100):
                            rec["out_of_range_shutdown"] = v
                    for k in ("prediction_without_policy", "prediction_with_new_policy"):
                        if k not in data:
                            rec[f"missing_{k}"] = True
                        elif isinstance(data[k], (int, float)) and data[k] < 0:
                            rec[f"negative_{k}"] = data[k]
        except Exception:
            rec["raw_json_unreadable"] = True
        try:
            return orig_parse(self, text)
        except Exception as e:
            rec["ok"] = False
            rec["error"] = f"{type(e).__name__}: {e}"[:200]
            raise
        finally:
            _emit(rec)

    def _call_openai_counted(self, prompt):
        # Identical request to the authors' _call_openai; only the
        # response handling differs (usage capture + reasoning strip).
        create_kwargs = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.temperature,
            "response_format": {"type": "json_object"},
        }
        if self.reasoning_effort is not None:
            create_kwargs["reasoning_effort"] = self.reasoning_effort
        if self.max_completion_tokens is not None:
            create_kwargs["max_completion_tokens"] = self.max_completion_tokens
        t0 = time.time()
        response = self.client.chat.completions.create(**create_kwargs)
        content = response.choices[0].message.content
        stripped_content, did_strip = _strip_reasoning(content)
        usage = getattr(response, "usage", None)
        _emit({
            "event": "call",
            "model": self.model,
            "seconds": round(time.time() - t0, 3),
            "prompt_tokens": getattr(usage, "prompt_tokens", None),
            "completion_tokens": getattr(usage, "completion_tokens", None),
            "total_tokens": getattr(usage, "total_tokens", None),
            "reasoning_stripped": did_strip,
        })
        return stripped_content

    li.LLMInterface._parse = _parse_counted
    li.LLMInterface._call_openai = _call_openai_counted
    _STATE["patched"] = True
    _emit({"event": "adapter_patched"})
    return True


class _LazyPatchFinder:
    """Patch llm_interface right after it is imported, if the early
    import in sitecustomize ran before the authors' dir was on sys.path.
    (The legacy find_module protocol is gone in Python 3.12, so this
    wraps the loader's exec_module via find_spec.)"""

    def find_spec(self, name, path=None, target=None):
        if name != "llm_interface":
            return None
        try:
            sys.meta_path.remove(self)
        except ValueError:
            pass
        try:
            import importlib.machinery
            spec = importlib.machinery.PathFinder.find_spec(name, path)
        except Exception:
            return None
        if spec is not None and spec.loader is not None:
            orig_exec = spec.loader.exec_module

            def exec_module(module, _orig=orig_exec):
                _orig(module)
                _patch()

            spec.loader.exec_module = exec_module
        return spec


try:
    if _LOG and not _patch():
        sys.meta_path.insert(0, _LazyPatchFinder())
except Exception:
    pass
