# The AI engineer playbook

- `AI-Engineer-Playbook.pdf`: the whole book, offline
- `site/index.html`: the same book with search, calculators and a quiz
- `chapters/`: the text, in Markdown
- `labs/`: the programs behind the code and charts

Run the labs:

    pip install torch numpy matplotlib scikit-learn markdown pygments
    cd labs && sh fetch_refs.sh refs        # papers and Shakespeare; needs pdftotext
    python gpt.py refs/shakes.txt           # about 2 minutes on 4 CPU cores
    python bpe.py refs/shakes.txt; python rag.py refs
    python agent.py                         # the others take no arguments
    cd .. && python build.py                # rebuild the site
    node pdf.js                             # rebuild the PDF; needs playwright
