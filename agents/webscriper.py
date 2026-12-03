import os
from dotenv import load_dotenv
from scraper import fetch_website_contents
from IPython.display import Markdown, display
from openai import OpenAI




# Step 1: Create your prompts

system_prompt = """
You are an AI study assistant focused on technology and software engineering.

Your job is to read technical content provided by the user, such as articles from programming, AI, cloud, DevOps, cybersecurity, or software engineering websites.

After reading the content:
1. Identify the most important concepts.
2. Create clear questions that test whether the user truly understands the material.
3. Include a mix of beginner, intermediate, and challenging questions.
4. Prefer questions that require explanation and reasoning instead of simple memorization.
5. Do not provide the answers unless the user explicitly asks for them.
6. Keep the questions relevant only to the provided content.
"""


client = OpenAI()


def create_message(url):
    website_content = fetch_website_contents(url)
    user_prompt = f"""
    Read the following technical article and create practice questions based on it.
    Website:
    {url}
    Article content:
    {website_content}
    Create:
    - 3 beginner questions
    - 3 intermediate questions
    - 2 challenging questions
    Do not give me the answers.
    """

        
    # Step 2: Make the messages list

    messages = [
        {"role":"assistant", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]# fill this in

    return messages

# Step 3: Call OpenAI
def generate_questions(url):
    messages = create_message(url)
    response = client.chat.completions.create(model="gpt-6-luna", reasoning_effort="none", messages=messages)
    # Step 4: print the result
    return response.choices[0].message.content


url = "https://example.com/python-virtual-environments"
questions = generate_questions(url)
print(questions)