**Live app:** https://abbreviation-generator.streamlit.app/

Abbreviation Generator



This is a Python-based web app that generates a list of abbreviations from an uploaded file.



**Features**

* Upload a PDF, TXT, HTML/HTM or DOCX file
* Finds abbreviations written in parentheses, e.g. Natural Language Processing (NLP)
* Matches each abbreviation to its full form and lists them alphabetically
* Handles plurals (e.g. IPCs → IPC), hyphenated line breaks and text inside Word tables



**How to use**

* Open the app.
* Upload a file.
* Click Submit to see the abbreviations found.



**Run locally**



* bash
* pip install -r requirements.txt
* streamlit run app.py



**Built with**

* Streamlit: web interface
* pdfminer.six: PDF text extraction
* python-docx: Word document reading
* BeautifulSoup: HTML parsing

