# 🚀 Quick Start: Streamlit Dashboard

## Run the Dashboard

### Method 1: Command Line
```bash
streamlit run streamlit_app.py
```

### Method 2: Python Script
```bash
python run_streamlit.py
```

### Method 3: VS Code
1. Press `F5`
2. Select "Streamlit: Run Dashboard"

## First Time Setup

1. **Install dependencies**:
   ```bash
   pip install streamlit plotly pandas
   ```

2. **Set API key** in `multi_agent_support/.env`:
   ```
   COHERE_API_KEY=your_key_here
   ```

3. **Run the dashboard** (see methods above)

## Dashboard Tabs

- **💬 Chat Interface**: Test the system interactively
- **📊 Analytics**: View performance metrics and charts
- **📝 Logs**: See detailed logs and prompt traces
- **🧪 Test Scenarios**: Run predefined test cases
- **📈 Evaluation**: View evaluation metrics

## Quick Test

1. Open the dashboard
2. Go to "💬 Chat Interface" tab
3. Enter: "Thanks for resolving my issue!"
4. Click "🚀 Process Message"
5. View the response and classification

## Troubleshooting

**Dashboard won't start?**
- Check: `pip install streamlit`
- Verify COHERE_API_KEY is set
- Check port 8501 is available

**No metrics showing?**
- Process some messages first
- Metrics are generated after interactions

For full documentation, see `PART2_LLMOPS_GUIDE.md`

