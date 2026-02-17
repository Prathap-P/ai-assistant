# Quick Start Guide

## Setup

1. **Install dependencies**:
   ```bash
   ./scripts/setup.sh
   ```

2. **Configure environment**:
   - Edit `.env` file with your LM Studio settings
   - Default URL is `http://localhost:1234/v1`

3. **Start LM Studio**:
   - Open LM Studio
   - Load your Qwen vision model (e.g., Qwen2-VL)
   - Start the local server

## Testing

1. **Test permissions**:
   ```bash
   python scripts/test_permissions.py
   ```
   
   Grant permissions if prompted:
   - **Accessibility**: System Preferences → Security & Privacy → Privacy → Accessibility
   - **Screen Recording**: System Preferences → Security & Privacy → Privacy → Screen Recording

2. **Test LM Studio connection**:
   ```bash
   python scripts/test_lm_studio.py
   ```

## Running the Agent

### Dry-Run Mode (Safe Testing)
```bash
python -m src.main --mode dry-run
```
Actions are logged but not executed.

### Whitelist Mode
```bash
python -m src.main --mode whitelist
```
Only pre-approved actions from `config/whitelist.json` are executed.

### Supervised Mode
```bash
python -m src.main --mode supervised
```
You approve each action before execution.

### Autonomous Mode
```bash
python -m src.main --mode autonomous
```
⚠️ **Caution**: Agent executes actions automatically.

## Additional Options

```bash
# Custom capture interval
python -m src.main --interval 5

# With user goal
python -m src.main --goal "Open Chrome and search for Python"

# Debug logging
python -m src.main --log-level DEBUG
```

## Emergency Stop

**Press `Cmd + Shift + Esc` at any time to stop the agent immediately.**

## Logs

- General logs: `logs/agent.log`
- Action logs: `logs/actions.log`

## Configuration Files

- Environment: `.env`
- Whitelist: `config/whitelist.json`
