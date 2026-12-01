PromptShield-X
An AI-powered prompt injection detection firewall that uses Machine Learning, Regex-based detection, and context-aware risk scoring to identify malicious prompts and protect LLM-powered chatbots from prompt injection attacks.
PromptShield X – AI-Powered Prompt Injection Security Firewall

PromptShield X is an AI-based security firewall designed to detect and prevent prompt injection attacks before they reach a Large Language Model (LLM).

The system combines Machine Learning, Regex-based pattern detection, context-aware classification, and risk scoring to analyze user prompts and identify potentially malicious instructions.

It classifies prompts into three security levels:

- 🟢 ALLOW: Safe prompts are forwarded to the chatbot.
- 🟡 REVIEW: Suspicious prompts require manual approval before execution.
- 🔴 BLOCK: Malicious prompts are prevented from reaching the chatbot.

 Key Features
- Machine Learning-based prompt classification.
- Regex-based detection of suspicious patterns.
- Context-aware analysis to distinguish educational queries from malicious instructions.
- Risk scoring system (0–100).
- ALLOW, REVIEW, and BLOCK decision mechanism.
- Interactive Streamlit dashboard.
- Local LLM chatbot integration using Ollama.
- Prompt history and security analytics.
- Self-attack testing environment.

 Technologies Used
- Python
- Machine Learning
- Scikit-learn
- TF-IDF
- Logistic Regression
- Streamlit
- Ollama
- Llama 3.2
- Regex

Project Objective
To develop an additional security layer between users and AI chatbots that identifies suspicious prompts, reduces prompt injection risks, and improves the safety and reliability of LLM-based applications.
PromptShield X is a prototype security layer and does not guarantee complete protection against all prompt injection attacks.
