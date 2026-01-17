
Natural Language to SQL Query Generator (Prototype)

Project Description:
This project is a prototype Natural Language to SQL (NL→SQL) system that allows users to query a relational database using plain English. The system demonstrates how Large Language Models (LLMs) can be used to understand user intent and generate SQL queries over a realistic multi-table database.

The goal of this prototype is to validate feasibility under time constraints. The complete vision includes an intent-driven, JSON-based reasoning system with user confirmation and ambiguity handling.

How the System Works:
1. User enters a natural language query
2. The model extracts intent-related information
3. SQL is generated based on schema understanding
4. Query is executed on a SQLite database
5. Results are converted into human-readable explanations


How to Run the Project:

1. Clone the repository
   git clone https://github.com/Anurag-singh-6f27/Sql_query_generator.git

2. Create virtual environment
   python -m venv venv
   venv\Scripts\activate

3. Install dependencies
   pip install streamlit pandas python-dotenv requests

4. Create database
   python createDb.py

5. Run application
   streamlit run app.py



Future Scope:
- JSON-based intent reasoning
- User clarification and confirmation
- Safer deterministic SQL generation
- Ambiguity handling
- Explainable AI pipeline
