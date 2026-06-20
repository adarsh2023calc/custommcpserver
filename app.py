from flask import Flask, render_template, request, jsonify
from mcp import ClientSession, StdioServerParameters
from mcp.client.sse import sse_client
import json

app = Flask(__name__)

# Note: In a real app, you'd manage sessions per user.
# Here we define a route to call the MCP tool.
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/repos', methods=['GET','POST'])
async def get_repos():
    data = request.get_json(silent=True) or {}
    username = data.get('username') if request.method == 'POST' else request.args.get('username')

    if not username:
        return jsonify({"error": "Missing username parameter"}), 400

    # Connecting to the MCP Server via SSE
    async with sse_client("http://localhost:8000/sse") as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            
            result = await session.call_tool("list_repositories", {"username": username})

            if getattr(result, "isError", False):
                return jsonify({"error": "Tool call failed"}), 500

            if getattr(result, "structuredContent", None) is not None:
                structured = result.structuredContent
                if isinstance(structured, list):
                    return jsonify({"result": structured, "content": structured})
                return jsonify({"result": structured})

            if getattr(result, "content", None):
                contents = []
                for block in result.content:
                    text = getattr(block, "text", None)
                    if text:
                        try:
                            parsed = json.loads(text)
                            if isinstance(parsed, (dict, list)):
                                if isinstance(parsed, list):
                                    return jsonify({"result": parsed, "content": parsed})
                                return jsonify({"result": parsed})
                        except ValueError:
                            pass
                        contents.append(text)
                if len(contents) == 1:
                    return jsonify({"result": contents[0], "content": contents})
                return jsonify({"result": contents, "content": contents})

            return jsonify({"result": [], "content": []})

@app.route('/api/issue-understanding', methods=['POST'])
async def get_issue_understanding():
    data = request.get_json(silent=True) or {}
    username = data.get('username')
    repository = data.get('repo')
    issue_url = data.get('issue_url')

    if not username or not repository or not issue_url:
        return jsonify({"error": "Missing required parameters"}), 400

    # Implement the issue understanding logic here
    # For demonstration, we'll just return a placeholder response
    understanding = f"Understanding of issue at {issue_url} for {username}/{repository}"
    return jsonify({"understanding": understanding})

@app.route('/api/issues', methods=['GET','POST'])
async def get_issues():
    data = request.get_json(silent=True) or {}
    username = data.get('username') if request.method == 'POST' else request.args.get('username')
    repository = data.get('repo') if request.method == 'POST' else request.args.get('repo')

    if not username or not repository:
        return jsonify({"error": "Missing username or repo parameter"}), 400

    print(f"Received request for issues of {username}/{repository}")
    async with sse_client("http://localhost:8000/sse") as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            # Call the tool defined in github_server.py
            result = await session.call_tool("get_repo_issues", {"owner": username, "repo": repository})

            if getattr(result, "isError", False):
                return jsonify({"error": "Tool call failed"}), 500
            
      
            raw_content = result.content
            extracted_results = []

            for item in raw_content:
                try:
                    # 1. Parse the string inside 'text' into a dictionary
                    inner_data = json.loads(item.text)
                    
                    # 2. Map the keys to your new structure (text and link)
                    extracted_results.append({
                        "text": inner_data.get("title"),
                        "url": inner_data.get("url")
                    })
                except (json.JSONDecodeError, AttributeError):
                    continue

            # 3. Wrap it in the final 'results' key
            final_output = {"results": extracted_results}
            print(f"Final output: {final_output}")
            return jsonify(final_output)



if __name__ == '__main__':
    app.run(port=5000)