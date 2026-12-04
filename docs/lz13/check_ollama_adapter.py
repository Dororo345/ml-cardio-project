"""Offline protocol check, not evidence of a Windows/Ollama model execution."""
from io import BytesIO
import json
from pathlib import Path
from unittest.mock import patch
from pm_assistant.model import ask


def main():
    class Opener:
        def open(self, request, timeout):
            assert request.full_url == 'http://127.0.0.1:11434/api/generate'
            payload = json.loads(request.data)
            assert payload['stream'] is False
            assert payload['options']['temperature'] == 0
            assert payload['options']['seed'] == 42
            assert payload['model'] == 'qwen2.5:0.5b'
            assert timeout == 240
            assert 'Authorization' not in request.headers
            return BytesIO(json.dumps({'response':'{"claims":[]}'}).encode())
    with patch('pm_assistant.model.build_opener', return_value=Opener()):
        assert ask([], version='v4', backend='ollama', endpoint='http://127.0.0.1:11434') == '{"claims":[]}'
    result = {'protocol_test':'passed', 'transport':'mocked', 'real_ollama_execution':False,
              'note':'This does not validate a Windows installation or model quality.'}
    (Path(__file__).parent/'evidence/ollama-adapter.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))


if __name__=='__main__':
    main()
