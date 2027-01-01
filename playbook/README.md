# The playbooks

| Volume | Folder | Book |
|---|---|---|
| 1. AI engineer | `ai/` | `AI-Engineer-Playbook.pdf` |
| 2. Machine learning | `ml/` | `Machine-Learning-Playbook.pdf` |
| 3. Deep learning | `dl/` | `Deep-Learning-Playbook.pdf` |
| 4. Agentic and GenAI | `genai/` | `Agentic-GenAI-Playbook.pdf` |
| 5. Advanced | `advanced/` | `Advanced-AI-Playbook.pdf` |

In each folder: `chapters/` is the text, `labs/` holds the programs behind the code and charts, `site/index.html` is the book with search, calculators and a quiz, and `book.py` sets its look.

Run the labs (Python 3.12):

    pip install torch numpy pandas matplotlib scikit-learn lightgbm markdown pygments
    export PYTHONPATH=$PWD/labs
    sh labs/fetch_data.sh data && export DATA=$PWD/data     # volumes 2 to 5, about 250 MB
    python ml/labs/trees.py                                 # each lab is one file
    python build.py ml                                      # rebuild a site
    node pdf.js ml Machine-Learning-Playbook.pdf            # rebuild a PDF; needs playwright

`dl/labs/generate.py` takes `vae`, `gan` or `flow`, and `dl/labs/regular.py` takes `reg` or `dd`.

Volume 1 also needs reference texts: `sh ai/labs/fetch_refs.sh refs`, then `python ai/labs/gpt.py refs/shakes.txt`, `python ai/labs/bpe.py refs/shakes.txt` and `python ai/labs/rag.py refs`.
