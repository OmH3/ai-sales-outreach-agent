#### **setup.py**

from setuptools import setup, find_packages

setup(
    name="sales-outreach-agent",
    version="0.1.0",
    description="AI-powered sales outreach agent using LangGraph",
    author="Your Name",
    author_email="your.email@example.com",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "langgraph>=1.0.4",
        "langchain>=1.1.0",
        "langchain-groq>=1.1.0",
        "fastapi>=0.115.0",
        "streamlit>=1.40.0",
        "python-dotenv>=1.2.1",
    ],
    extras_require={
        "dev": [
            "pytest>=8.3.0",
            "black>=24.0.0",
            "ruff>=0.7.0",
        ]
    },
)