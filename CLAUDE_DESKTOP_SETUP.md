# Adding MusicGen Agent to Claude Desktop

## Quick Setup

Add this configuration to your Claude Desktop settings:

1. Open Claude Desktop
2. Go to Settings → Developer → Edit Config
3. Add the following to your configuration:

```json
{
  "musicgen-agent": {
    "command": "python",
    "args": [
      "/Users/speed/Downloads/Paper2Agent/MusicGen_Agent/src/MusicGen_Agent_mcp.py"
    ],
    "env": {
      "PYTHONPATH": "/Users/speed/Downloads/Paper2Agent/MusicGen_Agent"
    }
  }
}
```

## Available Tools

After adding the MCP server, you'll have access to these tools:

### Music Generation Tools
- `initialize_musicgen` - Initialize MusicGen-Small model
- `generate_music_from_prompt` - Generate music from text descriptions
- `save_generated_audio` - Save generated music to WAV files

### Example Prompts for Claude

Once configured, you can ask Claude:
- "Generate relaxing piano music for 10 seconds"
- "Create an upbeat electronic dance track"
- "Make jazz music with saxophone and drums"
- "Generate classical orchestral music for a movie"

## Requirements

Make sure you have installed the dependencies:
```bash
cd /Users/speed/Downloads/Paper2Agent/MusicGen_Agent
pip install -r requirements.txt
```

## Troubleshooting

If the server doesn't start:
1. Check Python path: `which python`
2. Verify dependencies: `pip list | grep transformers`
3. Test manually: `python src/MusicGen_Agent_mcp.py`

## Memory Usage

MusicGen-Small requires ~4-6GB RAM during generation. Make sure you have enough memory available.