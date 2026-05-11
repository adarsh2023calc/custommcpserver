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
            data = json.loads(result.content[0].text)
            return jsonify(data)

if __name__ == '__main__':
    app.run(port=5000)