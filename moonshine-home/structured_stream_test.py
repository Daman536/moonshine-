"""Live test: structured output via STREAMING against the Tongji gateway."""
import time, json, sys
sys.path.insert(0, r"D:\人工智能与数学\Moonshine")
from moonshine.providers import OpenAIChatCompletionsProvider

p = OpenAIChatCompletionsProvider(
    model="DeepSeek-V4.1-Flash",
    base_url="https://agi.tongji.edu.cn/v1",
    api_key_env="DEEPSEEK_API_KEY",
    timeout_seconds=120,
    temperature=0.2,
    structured_output_format="json_object",
    stream=True,
)
schema = {
    "type": "object",
    "properties": {
        "records": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"type": {"type": "string"}, "content": {"type": "string"}},
                "required": ["type", "content"],
            },
        }
    },
    "required": ["records"],
}
t0 = time.time()
try:
    out = p.generate_structured(
        system_prompt="You are a test archivist.",
        messages=[{"role": "user", "content": "Return one record: type=research_note, content=hello streaming test."}],
        response_schema=schema,
        schema_name="test_archive",
    )
    print("ELAPSED %.1fs" % (time.time() - t0))
    print(json.dumps(out, ensure_ascii=False)[:300])
except Exception as e:
    print("FAILED %.1fs: %r" % (time.time() - t0, e))
