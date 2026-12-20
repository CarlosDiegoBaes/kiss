# Jobs API

Send the workspace identity in X-Workspace.

- POST /jobs accepts a request key and JSON payload. A new job returns 201. Repeating the same key and payload in the same workspace returns the original job with 200. Reusing that key with a different payload returns 409 and leaves the original job unchanged. Keys are independent across workspaces.
- GET /jobs/{id} returns a job in the requesting workspace, or 404 if it is not accessible.
- Requests without a workspace return 400. Jobs and request keys survive a server restart.
