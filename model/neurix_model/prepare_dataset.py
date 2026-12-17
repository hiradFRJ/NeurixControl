import argparse
from .config import ModelConfig
from .dataset import AgentTraceDataset

def main():
    parser = argparse.ArgumentParser(description="Validate a Neurix agent-trace JSONL dataset")
    parser.add_argument("--data", required=True)
    args = parser.parse_args()
    data = AgentTraceDataset(args.data, ModelConfig())
    print(f"Dataset valid: {len(data)} examples")
    print("Schema: instruction (string), response (string), image (optional relative path)")

if __name__ == "__main__":
    main()
