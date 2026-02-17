# AI Vision Agent - Project Overview

## Architecture

```
┌─────────────────────────────────────────┐
│          Agent Loop (Main)              │
│  - Orchestrates execution cycle         │
│  - Manages state machine                │
└─────────────────────────────────────────┘
           │
           ├──► Screen Capture Module
           │    • PyAutoGUI screenshot
           │    • macOS active window (Quartz)
           │    • Image resize & compression
           │
           ├──► LM Studio Client
           │    • OpenAI-compatible API
           │    • Vision message formatting
           │    • Retry logic (tenacity)
           │
           ├──► Action System
           │    • Parser: Extract JSON from response
           │    • Validator: Safety checks
           │    • Executor: PyAutoGUI actions
           │
           └──► Safety Manager
                • 4 modes: dry-run, whitelist, supervised, autonomous
                • Rate limiting
                • Kill switch (Cmd+Shift+Esc)
```

## Project Structure

```
ai-assistant/
├── src/
│   ├── actions/          # Action types, parser, executor, validator
│   ├── agent/            # Main agent loop
│   ├── capture/          # Screen capture module
│   ├── config/           # Configuration settings
│   ├── llm/              # LM Studio client
│   ├── safety/           # Safety manager & kill switch
│   ├── utils/            # Logging utilities
│   └── main.py           # CLI entry point
├── scripts/
│   ├── setup.sh                  # Setup script
│   ├── test_permissions.py       # Permission testing
│   ├── test_lm_studio.py         # LM Studio connectivity test
│   └── demo_single_action.py     # Single action demo
├── config/
│   └── whitelist.json.example    # Whitelist configuration
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment template
└── QUICKSTART.md                 # Quick start guide
```

## Next Steps

### 1. Setup Environment
```bash
# Run setup script
./scripts/setup.sh

# Or manual setup:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure
```bash
# Copy and edit environment file
cp .env.example .env
# Edit .env with your LM Studio URL and model name
```

### 3. Test
```bash
# Test permissions
python scripts/test_permissions.py

# Test LM Studio connection
python scripts/test_lm_studio.py

# Try single action demo
python scripts/demo_single_action.py
```

### 4. Run Agent
```bash
# Start in dry-run mode (safe)
python -m src.main --mode dry-run

# Or with options
python -m src.main --mode supervised --goal "Open Safari"
```

## Safety Modes

1. **dry-run**: Logs actions without executing (default, safest)
2. **whitelist**: Only executes pre-approved actions in `config/whitelist.json`
3. **supervised**: Prompts for approval before each action
4. **autonomous**: Executes all actions automatically (caution!)

## LM Studio Setup

1. Download and install LM Studio
2. Download Qwen vision model (e.g., Qwen2-VL)
3. Load the model in LM Studio
4. Start local server (default: `http://localhost:1234`)
5. Verify in settings: `.env` → `LM_STUDIO_URL`

## macOS Permissions

Required permissions:
- **Accessibility**: For keyboard/mouse control
- **Screen Recording**: For taking screenshots

Grant in: System Preferences → Security & Privacy → Privacy

## Troubleshooting

### Import Errors
```bash
# Make sure you're in virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

### Permission Denied Errors
Run `python scripts/test_permissions.py` and grant permissions when prompted.

### LM Studio Connection Failed
1. Check LM Studio is running
2. Verify local server is started
3. Confirm URL in `.env` matches LM Studio

### Agent Not Responding
- Check logs in `logs/agent.log`
- Try `--log-level DEBUG` for detailed output
- Press Cmd+Shift+Esc to emergency stop

## Customization

### Add Custom Actions
Edit `src/actions/types.py` to add new action types, then update:
- `src/actions/parser.py` - Parse new action format
- `src/actions/executor.py` - Execute new action
- `src/llm/studio_client.py` - Update system prompt

### Modify Whitelist
Edit `config/whitelist.json`:
```json
{
  "allowed_actions": ["move", "click", "type"],
  "allowed_regions": [
    {"name": "Safe area", "x": 0, "y": 0, "width": 1000, "height": 800}
  ]
}
```

### Adjust Capture Interval
In `.env`:
```
CAPTURE_INTERVAL=5.0  # Seconds between captures
```

## Development

### Running Tests
```bash
# Test individual components
python scripts/test_permissions.py
python scripts/test_lm_studio.py

# Demo single action
python scripts/demo_single_action.py
```

### Debugging
```bash
# Enable debug logging
python -m src.main --log-level DEBUG --mode dry-run
```

## Future Enhancements

Potential improvements:
- [ ] Screen change detection (only analyze on changes)
- [ ] Image annotation showing where agent looked/clicked
- [ ] Task memory/state persistence
- [ ] Multi-step task planning
- [ ] Voice command integration
- [ ] Web UI dashboard
- [ ] Recording and replay of agent sessions
