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

@app.route('/api/repos', methods=['POST'])
async def get_repos():
    username = request.json.get('username')

    # Connecting to the MCP Server via SSE
    async with sse_client("http://localhost:8000/sse") as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            # Call the tool defined in github_server.py
            result = await session.call_tool("list_repositories", {"username": username})

            print(result)  # Debugging output to see the structure of the result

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

if __name__ == '__main__':
    app.run(port=5000)