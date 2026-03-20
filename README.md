# 🥘 Abgoosht — the classic and agentic-based MiniC obfuscator & deobfuscator.

[![Python Version](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/release/python-311/)
[![Docker](https://img.shields.io/badge/docker-supported-blue.svg)](https://hub.docker.com)
[![License](https://img.shields.io/badge/license-Unlicensed-orange)]()
[![Issues](https://img.shields.io/github/issues-raw/dwin-gharibi/abgoosht)](https://github.com/dwin-gharibi/abgoosht/issues)
[![Language](https://img.shields.io/github/languages/top/dwin-gharibi/abgoosht)](https://github.com/dwin-gharibi/abgoosht)
[![Build](https://img.shields.io/badge/Build-Manual-lightgrey)]()
[![Gradio](https://img.shields.io/badge/UI-Gradio-ffcf49)](https://gradio.app/)
[![CI Status](https://img.shields.io/badge/CI-No%20CI-lightgrey)]() <!-- Add actual CI badge if configured -->
[![Security](https://img.shields.io/badge/Security-Educational%20Use-red.svg)](#%EF%B8%8F-disclaimer--security-notes)

---

## 🥘What is abgoosht?

**abgoosht** is a comprehensive **MiniC code obfuscation and deobfuscation framework** with both classical and AI agent-based transformation capabilities.

- 💾 **Input**: MiniC/C-like source code
- 📤 **Output**: Hardened or clarified source code, depending on module
- 🧩 **Modes**: CLI, Gradio Web UI, Python API
- 🛡️ **Purpose**: Security research, pedagogy, code analysis, AI-driven transformation experiments

### 🧠 Major Functionalities

- **Obfuscator**: Makes code harder to read/analyze
- **Deobfuscator**: Attempts to restore readability of obfuscated code
- **AI Agent-based Modules**: Obfuscation and deobfuscation using ML/AI models or rules, for advanced, adaptive transformations

---

## 🏗 Architecture Overview

The Abgoosht system is designed as a modular pipeline that processes MiniC code through multiple transformation stages. At its core, it integrates a custom parsing and transformation engine written in C++, which handles lexical analysis, parsing, abstract syntax tree generation, and code regeneration. Surrounding this core is an orchestration layer that connects user interfaces, AI agents, and benchmarking tools. The system supports both obfuscation and deobfuscation flows, allowing the same architecture to operate in reverse depending on the selected mode.

![abgoosht system design](./docs/images/system-design.png)

## 🔄 Processing Pipeline and Data Flow

User input enters the system through interfaces such as a web UI or CLI, after which it is routed into the transformation pipeline. The pipeline begins with lexical analysis and parsing to construct an intermediate representation of the code. This representation is then passed through various transformation modules, including classical obfuscation techniques and AI-driven transformations. Once processing is complete, the code is regenerated and optionally evaluated using a benchmarking container that measures correctness, performance, and structural changes. Feedback from AI agents can also be looped back into the system to iteratively refine transformations.

## 🤖 AI Integration and Extensibility

A key aspect of Abgoosht’s design is its integration of AI agents that enhance both obfuscation and deobfuscation processes. These agents can analyze code structure, suggest transformations, and adapt strategies dynamically based on context. The system is built to be extensible, allowing developers to add new transformation techniques, plug in different AI models, or customize parsing rules. This flexibility makes Abgoosht suitable for research, experimentation, and real-world applications where evolving code transformation strategies are required.

---

## 🚩 Table of Contents

1. [Features](#features)
1. [Project Structure & Modules](#project-structure--modules)
1. [Quick Start](#quick-start)
1. [Obfuscator Module](#obfuscator-module)
1. [Deobfuscator Module](#deobfuscator-module)
1. [AI Agent-based Transformations](#ai-agent-based-transformations)
1. [Extending the System](#extending-the-system)
1. [Examples](#examples)
1. [Usage Scenarios](#usage-scenarios)
1. [Troubleshooting & FAQ](#troubleshooting--faq)
1. [Roadmap](#roadmap)
1. [Contributing](#contributing)
1. [Acknowledgments](#acknowledgments)
1. [Disclaimer & Security Notes](#-disclaimer--security-notes)
1. [License](#license)

---

## ⭐️ Features

- **Multi-transform Obfuscator**: 20+ techniques (renaming, dead code, block reordering, etc)
- **Deobfuscator**: Rule-based and experimental AI methods for code recovery
- **Gradio Web UI**: Visual, point-and-click interface for uploading source & tweaking parameters
- **CLI Tool**: Batch and automated workflows
- **Dockerized**: Cross-platform and reproducible environments
- **Modular Architecture**: Add/remove techniques easily
- **Benchmark Tools**: Evaluate quality, speed, resiliency of transformations
- **AI Integration**: Optional transformer/LLM-based smart obfuscation and deobfuscation (see [AI Agent-based Transformations](#ai-agent-based-transformations))

---

## 🏗 Project Structure & Modules

```shell
abgoosht/
├── main.py                 # CLI tool for obfuscation
├── gradio_app.py           # Gradio-based web app UI
├── requirements.txt         # Python dependencies
├── Dockerfile              # Container build script
├── benchmark_runner.py     # Benchmark automation
│
├── obfuscator/             # All classical and AI-based obfuscators
│   ├── parser.py
│   ├── transformer.py
│   ├── generators.py
│   ├── techniques/         # Individual technique classes per file
│   └── ...
│
├── deobfuscator/           # Rule-based & AI agent-based deobfuscation
│   ├── parser.py
│   ├── transformer.py
│   ├── generators.py
│   ├── techniques/         # Individual technique classes per file
│   └── ...
│
├── abgoosht_parser/        # Custom parser for the MiniC grammar
├── examples/               # Example MiniC files (original, obfuscated, restored)
└── ...
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- (Optional) Docker

### Clone

```bash
git clone https://github.com/dwin-gharibi/abgoosht.git
cd abgoosht
```

### Install Python Dependencies

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Command Line Obfuscation

```bash
python main.py -i input.mc -o output.mc
```

### Launch Web UI

```bash
python gradio_app.py
```
Then open the provided URL in your browser.

### Dockerized Usage

```bash
docker build -t abgoosht .
docker run -p 80:80 abgoosht
```

---

## 🌀 Obfuscator Module

Obfuscator applies layered code transformations to maximize difficulty of static analysis.

### Supported Techniques

<details>
<summary>Click for full list</summary>

- **VariableRenamer**: Randomizes variable names
- **DeadCodeInserter**: Adds non-executing code for confusion
- **MisleadingComments**: Adds misleading/irrelevant comments
- **IrrelevantLogging**: Introduces non-informative logs
- **FunctionSplitter**/**InlineFunctions**: Code splitting/inline expansion
- **ExprComplexifier**: Turns simple expressions into complicated ones
- **AliasGenerator**: Introduces variable aliases and shims
- **ConstantFolding**/**MacroHell**: Constant transformations and macro use
- **ReorderBlocks**: Alters block sequence
- **DummyControl**: Inserts fake branches/loops
- **TypeMisleading**/**StructObfuscator**: Obscures type information
- **ControlFlattener**: Makes control flow harder to follow
- **JunkInserter**: Injects extraneous (but safe) code
- **OpaquePredicate**/**FakeRecursion**: Use misleading conditions and call patterns
- **LoopUnroller**, **FunctionSplitter**
- **Custom**: Easily add your technique in `obfuscator/techniques/`

</details>

---

## ♻️ Deobfuscator Module

Attempts to **restore original code structure and readability**. Useful for:

- Security analysis / forensics
- Educational demos on reverse engineering
- Evaluating effectiveness of obfuscation

### Approaches:

- **Rule-based**: Pattern matches obfuscated constructs and attempts to revert them.
- **Refactoring**: Removes/restructures dummy/opaque/junk blocks.
- **Comment Cleaning**: Strips or paraphrases misleading comments.
- **AI Agent**: Uses LLMs or transformer models to "translate" obfuscated code back to idiomatic MiniC.  
  *State: Experimental; results may vary depending on model quality.*

---

## 🤖 AI Agent-based Obfuscator & Deobfuscator

### What is an "AI Agent" here?

An **AI agent** in abgoosht refers to a (possibly LLM-based) Python component that analyzes code with the intent to *contextually* choose/adapt obfuscation or deobfuscation transforms:

- Can use pre-trained or fine-tuned Language Models (like GPT, Llama, etc)
- Makes transformation decisions based on code semantics, not just syntax patterns
- May generate novel obfuscations or infer human-intended structure

### Example AI Workflows:

- **Obfuscation**: The agent identifies kernels of logic and chooses a *dynamic* blend of transformations, or generates constructs beyond fixed hand-coded rules.
- **Deobfuscation**: The agent attempts to recover human-readable logic, possibly combining multiple steps (renaming, restructuring, paraphrasing).

> **Current status:**  
> The AI modules require integration with external APIs or additional model checkpoints.  

---

## 🛠️ Extending the System

- **Add new obfuscators**: Just drop a file/class in `obfuscator/techniques/` and register in `main.py`.
- **Add new deobfuscators**: Similar pattern in `deobfuscator/`.

---

## 💡 Example Session

### CLI Obfuscation

```bash
python main.py -i clean_example.mc -o garbled_example.mc
```

### Deobfuscation

```bash
python deobfuscator/main.py -i garbled_example.mc -o restored_example.mc
```

---

## 📚 Usage Scenarios

- **Researchers**: Modeling and measuring the resilience of various obfuscation strategies.
- **Students & Instructors**: Demonstrate compiler/transformation concepts.
- **Security Analysts**: Evaluate or test code hardening techniques.
- **AI Developers**: Experiment with language models for code transformation.

---

## 🧩 Directory Structure Expanded

| Path                       | Purpose                                 |
|----------------------------|-----------------------------------------|
| main.py                    | CLI tool for obfuscator                 |
| gradio_app.py              | Launches Gradio UI                      |
| benchmark_runner.py        | Benchmarking, experimentation scripts   |
| requirements.txt           | Python dependencies                     |
| Dockerfile                 | Reproducible container build            |
| obfuscator/                | Classical and AI-based obfuscator code  |
| obfuscator/techniques/     | Each file = one obfuscation strategy    |
| deobfuscator/              | Classical and AI-based deobfuscators    |
| abgoosht_parser/           | MiniC/C parser implementation           |
| examples/                  | MiniC code for examples/tests           |

---

## 🧐 Advantages & Limitations

### Benefits

- Flexible, modular, and extensible for many workflows
- Unifies classical & ML-based approaches
- Educational: clear code structure, many comments, easy to follow
- Ready-to-use with Docker and UI

### Limitations

- AI modules require additional setup (API keys, local models)
- The project is specialized for MiniC, not C/C++
- Not designed for commercial obfuscation-grade protection

---

## 📝 Roadmap

- [ ] AI agent: pre-configured inference with open-source LLMs
- [ ] Add more transformation patterns (structural, semantic)
- [ ] Expand deobfuscator’s reasoning
- [ ] CI/CD and auto-badges
- [ ] More examples/tutorials
- [ ] Public API endpoints

---

## ❓ Troubleshooting & FAQ

#### Q: Code doesn't obfuscate or returns errors?
- Check your input conforms to MiniC standards.
- Make sure all dependencies are installed.

#### Q: Can this handle huge codebases?
- Performance may vary. Obfuscation is designed for small-medium MiniC/C-like programs.

#### Q: Can deobfuscator fully recover my code?
- No tool guarantees “perfect” deobfuscation, especially after heavy/AI transformations — treat as a best effort.

---

## 🤝 Contributing

1. Fork, branch, PR!
2. Try to keep style consistent and document new obfuscation techniques.
3. AI/ML contributions especially welcome.

---

## 🙏 Acknowledgments

- Python & Gradio team
- OpenAI, Meta, HuggingFace LLM contributors (for AI modules)
- Early testers & reviewers

---

## 🛡️ Disclaimer & Security Notes

- abgoosht is **for RESEARCH AND EDUCATIONAL PURPOSES** only.
- It is **not** meant for production grade software protection.
- Authors are **not responsible** for misuse or legal issues arising from generated code.
