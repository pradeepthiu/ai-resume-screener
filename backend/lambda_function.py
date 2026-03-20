import json
import base64
import os
import urllib.request
import urllib.error
import time


def lambda_handler(event, context):
    if event.get('httpMethod') == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST, OPTIONS'
            },
            'body': ''
        }

    try:
        body = json.loads(event['body'])
        resume_base64 = body['resume']
        job_description = body['job_description']
        result = analyze_with_gemini(resume_base64, job_description)
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST, OPTIONS'
            },
            'body': json.dumps(result)
        }
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': str(e)})
        }


def analyze_with_gemini(resume_base64, job_description):
    api_key = os.environ['GEMINI_API_KEY']

    prompt = """You are an expert resume screener. Analyze the resume against the job description below.

JOB DESCRIPTION:
""" + job_description + """

Return ONLY a JSON object like this with no markdown or backticks:
{"score": 75, "summary": "Good match with some gaps.", "matching_skills": ["AWS", "Python"], "missing_skills": ["Docker"], "recommendation": "Add Docker experience."}"""

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + api_key

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.3, "maxOutputTokens": 500}
    }

    data = json.dumps(payload).encode('utf-8')

    for attempt in range(3):
        try:
            req = urllib.request.Request(
                url,
                data=data,
                headers={'Content-Type': 'application/json'}
            )
            with urllib.request.urlopen(req, timeout=25) as response:
                result = json.loads(response.read().decode('utf-8'))
                text = result['candidates'][0]['content']['parts'][0]['text'].strip()
                text = text.replace('```json', '').replace('```', '').strip()
                parsed = json.loads(text)
                if 'score' not in parsed:
                    parsed['score'] = 50
                if 'matching_skills' not in parsed:
                    parsed['matching_skills'] = []
                if 'missing_skills' not in parsed:
                    parsed['missing_skills'] = []
                if 'summary' not in parsed:
                    parsed['summary'] = 'Analysis complete.'
                if 'recommendation' not in parsed:
                    parsed['recommendation'] = 'Review the job requirements carefully.'
                return parsed
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(10)
                continue
            raise e