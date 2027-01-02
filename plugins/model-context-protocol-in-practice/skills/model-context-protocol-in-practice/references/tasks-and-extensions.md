---
title: "Model Context Protocol in Practice"
chapter: "Run long work as tasks"
chapter_id: tasks-and-extensions
book: model-context-protocol-in-practice
edition: 2027.01.3
verified: 2027-01-01
edition_code: X1A4-CB4G
canonical: https://rollingedition.com/model-context-protocol-in-practice/tasks-and-extensions
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Run long work as tasks,” chapter 7 of Model Context Protocol in Practice, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/model-context-protocol-in-practice/tasks-and-extensions. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Run long work as tasks

By the end of this chapter you can negotiate a Model Context Protocol extension, run a slow restock report as a task that the client polls, let tasks expire and cancel them, and say what MCP Apps add to a tool. What the chapter states is true of the specification at revision 2026-07-28 and of `mcp` 2.4.1, the Python SDK.

Before [the shop](#the-shop) places its weekly order for kitchen and garden goods with its suppliers, a lead on its support team asks the host for a **restock report**: every product recounted, and the ones with fewer than 30 units across both warehouses listed for reordering. That is more than a count. The shop's API has a slow endpoint, `POST /stock/{sku}/recount`, which recounts one product in both warehouses and by default takes 3 seconds. In [Serve over Streamable HTTP](#streamable-http), the shop's `recount_stock` tool walks all 64 products through that endpoint and streams a progress report after each one, while the client keeps the HTTP response open.

At the API's default speed, 64 products take more than three minutes, and a call that long has to survive the host's timeout, every proxy between the host and the server, and a lead who closes a laptop. Chapter 6 showed, in [Cancel a call the client no longer needs](#cancel-a-call), that a Streamable HTTP client cancels a call by closing its stream, so a call whose connection drops takes its work with it.

Work like this fits another shape that the protocol offers. A **task**, in the Model Context Protocol (MCP), is a long-running request that the server works on in the background. The client checks its status and fetches the result later, instead of waiting with the connection open. It checks as often as the server suggests, and the result waits on the server until the client fetches it or the task's lifetime runs out.

Tasks aren't part of the core protocol. The **Tasks extension** to the Model Context Protocol lets a server answer a slow tool call at once with a reference to a task. The client uses the reference to check on the work and collect the result later. This chapter calls that reference the task's handle.

An **extension**, in the Model Context Protocol, is an optional addition to the core protocol, such as support for long-running tasks. It's used only when both client and server declare that they support it. So each side has to find out what the other supports before it relies on a task. This chapter negotiates an extension, runs the restock report as a task, and ends with when not to.

Every example serves the shop's MCP server over loopback Streamable HTTP, as chapter 6's do, with the shop's API beside it. Setup they share lives in `examples/lib/`, and two modules there are new. `lib.tasks` is the book's own small Tasks extension, which [Negotiate an extension](#negotiate-an-extension) introduces. `lib.restock` holds the restock report's work: it recounts every product through chapter 6's `lib.recount`, sets the task's status message after each one, and lists the products to reorder.

## Negotiate an extension {#negotiate-an-extension}

The core protocol is the part of the Model Context Protocol that its specification defines, without the optional extensions published separately. It's what a client and a server can fall back on when only one of them supports an extension. An [extension](#tasks-and-extensions) is something the protocol's maintainers, or anyone else, want to standardize without making it mandatory. Extensions became part of the protocol at revision 2026-07-28, when `ClientCapabilities` and `ServerCapabilities` gained an `extensions` field ([changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog)). The field maps each extension's identifier to a settings object, and an empty object means the extension is supported with no settings.

An **extension identifier** is the unique name of an optional addition to the Model Context Protocol, written as a vendor prefix, a slash and a name, such as `com.example/my-extension`. Clients and servers use it to say which extensions they support. Official extensions use the prefix `io.modelcontextprotocol`, and anyone else uses a reversed domain they own ([Extensions overview](https://modelcontextprotocol.io/extensions/overview)).

At the pinned revision, a client declares its extensions in every request, under `_meta["io.modelcontextprotocol/clientCapabilities"].extensions`, the same place it declares every other capability ([Carry the version and capabilities on every request](#request-meta)). A server lists its own in the result of `server/discover` ([Extensions overview](https://modelcontextprotocol.io/extensions/overview)). Both sides leave extensions off by default and need an explicit opt-in. When only one side supports an extension, the specification says that side "MUST either revert to core protocol behavior or reject the request with an appropriate error" ([versioning](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning)). So an extension is negotiated, not forked: a server that uses one still answers clients that don't.

Extensions also have a lifecycle. A policy adopted in September 2026, after the pinned revision, gives each extension a stage, Experimental, Beta or Stable, or a path into the core protocol ([SEP-3392](https://modelcontextprotocol.io/seps/3392-extension-lifecycle)). Tasks is at Beta, to Core, and MCP Apps, which [Know what MCP Apps add](#mcp-apps) covers, is Stable ([Extensions overview](https://modelcontextprotocol.io/extensions/overview)). A Beta extension may still change in ways that break clients.

The Tasks extension's identifier is `io.modelcontextprotocol/tasks`, and it defines no settings ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension)). The Python SDK, `mcp` 2.4.1, ships the framework for writing extensions, but not the Tasks extension itself. A server-side extension subclasses `mcp.server.extension.Extension`, sets `identifier`, and can add tools, resources and new request methods, or wrap `tools/call`. A client-side extension is a `ClientExtension`, which declares the identifier and can claim result shapes that the core protocol doesn't have (`mcp/server/extension.py`, `mcp/client/extension.py`).

The SDK has no `tasks/get` handler and no types for the extension's handle. The task types it does define belong to the experimental tasks of revision 2025-11-25 (`mcp_types`). The extension's only official SDK package, `@modelcontextprotocol/ext-tasks`, is TypeScript, and for the pinned revision it covers only the requester, the client side; its receiver support is for the 2025-11-25 tasks. No official package implements the extension's server side at the pinned revision ([ext-tasks](https://raw.githubusercontent.com/modelcontextprotocol/ext-tasks/main/README.md)).

So this book builds a small one. `lib.tasks` implements, on the SDK's framework, the part of the extension this chapter teaches: a `Tasks` server extension, a `TasksClient` client extension, and the methods `tasks/get` and `tasks/cancel`. It leaves out `tasks/update` and pushed notifications, and it keeps tasks in one process's memory. Use it to learn the protocol, and replace it with the SDK's own when a release ships one.

The shop's server passes `tasks.Tasks({"restock_report"})` to `MCPServer(extensions=[...])`, which tells it to answer every call to `restock_report` with a task. The tool itself calls `lib.restock`. Serving the shop's server to one client with `TasksClient` and one without shows both halves of the negotiation; the example reads the first client's declaration off the wire, and the second client also sends one `tasks/get`.

Example `declare-the-tasks-extension` (Python 3.12.15 · cryptography 51.0.1 · httpx2 2.18.4 · mcp 2.4.1 · mcp-types 2.4.1 · pydantic 2.14.4 · starlette 1.11.2 · uvicorn 0.58.0), passing in Edition 2027.01.3:

```python
"""Declare the Tasks extension on the shop's server, then show what a client gets with it and without it: both declarations, and the
Missing Required Client Capability error a client without it gets from the call and from the task method. The prose's point rests on those two errors."""
import asyncio
import json
import os

from mcp import Client
from mcp.server.mcpserver import MCPServer
from mcp.shared.exceptions import MCPError

from lib import loopback, restock, shop_api, tasks, wire

# only restock_report answers with a task; the server's other tools answer as usual
server = MCPServer("shop-support", version="0.7.0", extensions=[tasks.Tasks({"restock_report"})])


@server.tool(title="Restock report")
async def restock_report(below: int = 30) -> restock.RestockReport:
    """Recount every product's stock and list those with fewer than `below` units. Slow: runs as a task."""
    return await restock.run(below)


async def main() -> None:
    app = wire.record_http(server.streamable_http_app(), log="declare.jsonl")
    with loopback.serve(shop_api.create_app()) as api_url, loopback.serve(app) as base_url:
        os.environ.update(shop_api.server_env(api_url))
        async with Client(base_url + "/mcp", extensions=[tasks.TasksClient()]) as client:
            print("protocol revision:", client.protocol_version)
            print("server declares:", json.dumps(client.server_capabilities.extensions))
            await client.list_tools()
        async with Client(base_url + "/mcp") as plain:
            try:
                await plain.call_tool("restock_report")
            except MCPError as error:
                print("client without it:", error.error.code, error.error.message)
                # the specification's field, which lists the extensions the client lacked
                print("required:", json.dumps(error.error.data["requiredCapabilities"]))
            try:
                await tasks.get(plain.session, "any-task-id")       # the task methods check the declaration too
            except MCPError as error:
                print("tasks/get without it:", error.error.code)
    # the first tools/list the client sent, as the wire trace recorded it
    sent = next(e["request"] for e in wire.read_http_trace("declare.jsonl") if e["request"]["method"] == "tools/list")
    # at this revision a client declares its capabilities in the _meta of each request it sends
    print("client declares:", json.dumps(sent["params"]["_meta"]["io.modelcontextprotocol/clientCapabilities"]))


asyncio.run(main())
```

Output:

```text
protocol revision: 2026-07-28
server declares: {"io.modelcontextprotocol/tasks": {}}
client without it: -32021 Client did not declare required extension 'io.modelcontextprotocol/tasks'
required: {"extensions": {"io.modelcontextprotocol/tasks": {}}}
tasks/get without it: -32021
client declares: {"extensions": {"io.modelcontextprotocol/tasks": {}}}
```

The server declared `{"io.modelcontextprotocol/tasks": {}}`, and the client with the extension sent `{"extensions": {"io.modelcontextprotocol/tasks": {}}}` in the `_meta` of its `tools/list` request. Both are the identifier with an empty settings object.

The client without the extension called `restock_report` and got a JSON-RPC error: -32021 Client did not declare required extension 'io.modelcontextprotocol/tasks'. The error's data lists what that client lacked, `{"extensions": {"io.modelcontextprotocol/tasks": {}}}`. This is the specification's Missing Required Client Capability error, and the SDK's `require_client_extension()` raises it with the `requiredCapabilities` field filled in (`mcp/server/mcpserver/server.py`). The task methods check too. The same client's `tasks/get` got -32021, because the specification says servers MUST return that error for `tasks/get`, `tasks/update` and `tasks/cancel` from clients that didn't declare the extension ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension)). The SDK doesn't make that check for an extension's own methods, so `lib.tasks` calls `require_client_extension()` in each of them.

The shop rejects the call rather than falling back, because the fallback, a plain three-minute call, is the problem this chapter started from. A tool whose work is sometimes short could fall back instead, and answer clients without the extension the ordinary way.

**Working rule:** Turn an extension on only on a side that implements it, through the SDK's extension classes, never by writing the identifier into capabilities by hand. Decide, for each tool on the server, what a client without the extension gets: an ordinary result when the work can finish within a normal call, and error -32021 when it can't. Check the client's declaration on every request, because at the pinned revision each request declares its own.

## Start a task instead of waiting {#start-a-task}

The client in [Negotiate an extension](#negotiate-an-extension) declared that it can handle a task, and declaring is all the client does. The server alone decides, call by call and at the pinned revision, whether to answer with a task. A client that declared the extension "MUST be prepared to handle either `CallToolResult` or `CreateTaskResult`" ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension)). The same tool can answer one call at once and the next with a task, and nothing in its definition says which. In the experimental tasks of revision 2025-11-25, the client asked for a task with a `task` parameter on the request. That design is gone and not wire-compatible with the extension.

Three rules limit the server. It MUST NOT return a task to a client that didn't declare the extension on that request, even if the client declared it on an earlier one. Only `tools/call` can be answered with a task in this revision. And the server MUST NOT return the handle until the task is durably created, so that a `tasks/get` for it would already find it ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension)).

A **task handle**, in the Model Context Protocol, is what a server returns in place of the final result when a call will take a long time. It holds the task's ID and status, and the client uses the ID to check on the task and get the result later. On the wire it is a `CreateTaskResult`: a result whose `resultType` is `"task"` instead of `"complete"`. Beside the task's `taskId` and its `status`, it carries an optional `statusMessage`, the timestamps `createdAt` and `lastUpdatedAt`, its lifetime in `ttlMs`, and a suggested `pollIntervalMs` ([Tasks schema](https://raw.githubusercontent.com/modelcontextprotocol/ext-tasks/main/schema/2026-07-28/schema.ts)). The specification lets extensions add `resultType` values, and a client MUST treat a value it doesn't recognize as invalid ([overview](https://modelcontextprotocol.io/specification/2026-07-28/basic)). That rule is why a server never sends a task to a client that hasn't declared the extension.

`lib.tasks` puts all of this in `Tasks.intercept_tool_call`, the SDK's one hook around `tools/call`. For a call to `restock_report`, it checks the request's declaration, creates a task record with an ID from `secrets.token_urlsafe(24)`, and stores it. Then it starts the tool's ordinary handler in the background and returns the handle. Because the background work runs the same handler as a plain call, the task's result is exactly the `CallToolResult` a plain call returns. Timestamps come from `tasks.Clock`, a fake clock that starts on the shop's reference date, 30 June 2026, and moves only when an example moves it, so the output is the same on every run.

This run reuses the server from [the previous example](#negotiate-an-extension) and calls `restock_report` with `allow_claimed=True`, which returns the handle, not the finished report. It then sends one `tasks/get` straight after, to check that the server already holds the task.

Example `start-a-restock-report` (Python 3.12.15 · cryptography 51.0.1 · httpx2 2.18.4 · mcp 2.4.1 · mcp-types 2.4.1 · pydantic 2.14.4 · starlette 1.11.2 · uvicorn 0.58.0), passing in Edition 2027.01.3:

```python
"""Call restock_report and keep the handle the server answers with at once, instead of waiting for the report. The tasks/get sent straight after is the line the prose rests on: it finds the task, so the server stored it before the handle left."""
import asyncio
import os

from mcp import Client

from lib import http_mcp, loopback, shop_api, tasks, wire

server = http_mcp.load_server("declare-the-tasks-extension.py")     # the shop's server with the Tasks extension


async def main() -> None:
    app = wire.record_http(server.streamable_http_app(), log="start.jsonl")
    with loopback.serve(shop_api.create_app()) as api_url, loopback.serve(app) as base_url:
        os.environ.update(shop_api.server_env(api_url))
        async with Client(base_url + "/mcp", extensions=[tasks.TasksClient()]) as client:
            # allow_claimed hands back the handle itself, not the result the client would otherwise wait for
            handle = await client.session.call_tool("restock_report", {"below": 30}, allow_claimed=True)
            task = await tasks.get(client.session, handle.task_id)
    print("result type:", handle.result_type)
    print("handle fields:", ", ".join(sorted(handle.model_dump(by_alias=True, exclude_none=True))))
    print("status:", handle.status)
    print("created at:", handle.created_at)
    print("ttl ms:", handle.ttl_ms)
    print("poll interval ms:", handle.poll_interval_ms)
    print("task id length:", len(handle.task_id))
    print("tasks/get straight after:", task["status"])
    exchanges = wire.read_http_trace("start.jsonl")
    get = next(e for e in exchanges if e["request"]["method"] == "tasks/get")   # the tasks/get the client sent above
    # the trace stores header names in lowercase, so the lookup uses mcp-name
    assert get["request_headers"].get("mcp-name") == handle.task_id


asyncio.run(main())
```

Output:

```text
result type: task
handle fields: _meta, createdAt, lastUpdatedAt, pollIntervalMs, resultType, status, taskId, ttlMs
status: working
created at: 2026-06-30T09:00:00Z
ttl ms: 3600000
poll interval ms: 100
task id length: 32
tasks/get straight after: working
```

The call came back at once as a task, not the report. Its `resultType` was `task`, and its `status` was `working`. The handle's fields were _meta, createdAt, lastUpdatedAt, pollIntervalMs, resultType, status, taskId, ttlMs. The `_meta` field is the SDK's `serverInfo` stamp, added to every result at the pinned revision (`mcp/server/runner.py`).

The task was created at 2026-06-30T09:00:00Z on the fake clock. Its `ttlMs` was 3600000, one hour, and its `pollIntervalMs` was 100. The `tasks/get` sent straight after found the task `working`, which shows the server stored it before the handle left.

The task ID was 32 characters long, which encodes 192 random bits. The specification says task IDs may act as bearer handles, so servers MUST generate them with sufficient entropy that a third party cannot enumerate or guess them ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension)). Over Streamable HTTP, the client MUST also copy the ID into the `Mcp-Name` header of `tasks/get`, `tasks/update` and `tasks/cancel`, so that a load balancer can route every request for one task the same way. The client's `tasks/get` carried the task ID in `Mcp-Name`, because `lib.tasks` sets `name_param = "taskId"` on its request classes and the SDK's client fills the header from that field (`mcp_types/_types.py`).

**Working rule:** Answer with a task when the work can outlive the connection, and decide per call, not per tool, when some calls are short. Store the task before you return the handle, and generate its ID from a cryptographic random source, with at least 128 bits. Run the same code a plain call runs, so a task's result never differs from a plain result. Never return a task to a request that didn't declare the extension.

## Poll a task and fetch its result {#poll-a-task}

The handle from [Start a task instead of waiting](#start-a-task) said the restock report was `working`. A task has five statuses: `working`, `input_required`, `completed`, `failed` and `cancelled`. The last three end it ([Tasks overview](https://modelcontextprotocol.io/extensions/tasks/overview)). A terminal status, for a long-running task in the Model Context Protocol, is one that is final: `completed`, `failed` or `cancelled`. The task won't change again, so a client that sees one can stop checking. `failed` means a JSON-RPC error. A tool that ran and returned a result with `isError: true` ends `completed`, with that result inside, and the specification says `failed` MUST NOT be used for it ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension)). It is the same split chapter 3 drew between tool execution errors and protocol errors, in [Report failures as tool results](#tool-errors).

The client finds out where a task stands by polling. It sends `tasks/get` with the `taskId`, and it SHOULD wait the server's `pollIntervalMs` between polls, a value that may change from one reply to the next. Servers MAY rate-limit clients that poll faster. Each reply is the task, with `resultType` `"complete"`. When the task has completed, the reply carries `result`, which has the same structure as the result type of the original request ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension); [Tasks schema](https://raw.githubusercontent.com/modelcontextprotocol/ext-tasks/main/schema/2026-07-28/schema.ts)). For a tool, that is a `CallToolResult`. Clients SHOULD store task IDs durably, so that polling can resume after a crash or a restart.

A server may also push status changes. The client subscribes with `subscriptions/listen` for the task IDs it holds, and the server sends `notifications/tasks`, each carrying the full task. Polling stays the default ([Tasks overview](https://modelcontextprotocol.io/extensions/tasks/overview)), and `lib.tasks` implements only polling. A task that needs the user's input moves to `input_required` and carries input requests shaped like a Multi Round-Trip Request's ([Return an input request instead of a result](#return-an-input-request)), which the client answers with `tasks/update`. `lib.tasks` doesn't implement that either, and the restock report never asks.

In the SDK, polling belongs in a client extension. `TasksClient` claims the result type `"task"` with a `ResultClaim`. The claim's resolver gets the handle and a session for follow-up requests, and it must return the call's ordinary `CallToolResult` (`mcp/client/extension.py`). The resolver waits `pollIntervalMs`, sends `tasks/get`, and repeats until the task is terminal. `Client.call_tool` then returns the result as if the call had been plain. A client without a claim for `"task"` can't parse the handle: the SDK validates it as a `CallToolResult` and raises pydantic's `ValidationError`. `UnexpectedClaimedResult`, which carries the handle, is for a client that has the claim but calls `session.call_tool` without `allow_claimed=True` (`mcp/client/session.py`).

A host makes this call when a lead asks for the restock report. Through `TasksClient`, with `on_poll=` set to keep every `tasks/get` reply, a client calls `restock_report` with a threshold of 30 units.

Example `poll-the-restock-report` (Python 3.12.15 · cryptography 51.0.1 · httpx2 2.18.4 · jsonschema 4.26.0 · mcp 2.4.1 · mcp-types 2.4.1 · pydantic 2.14.4 · starlette 1.11.2 · uvicorn 0.58.0), passing in Edition 2027.01.3:

```python
"""Call restock_report through a client whose extension polls the task until it ends, and get the report back as an ordinary tool result. The asserts check that the report was still working on more than one poll and that its messages only counted up, which the prose relies on."""
import asyncio
import os

from mcp import Client

from lib import http_mcp, loopback, shop_api, tasks

server = http_mcp.load_server("declare-the-tasks-extension.py")     # the shop's server with the Tasks extension


async def main() -> None:
    polls = []
    with loopback.serve(shop_api.create_app()) as api_url, loopback.serve(server.streamable_http_app()) as base_url:
        os.environ.update(shop_api.server_env(api_url))
        # on_poll keeps every tasks/get reply, in the order the client received them
        async with Client(base_url + "/mcp", extensions=[tasks.TasksClient(on_poll=polls.append)]) as client:
            result = await client.call_tool("restock_report", {"below": 30})
    statuses = [p["status"] for p in polls]
    # dict.fromkeys drops repeated statuses but keeps their order, so each status is listed once
    print("statuses:", " then ".join(dict.fromkeys(statuses)))
    assert statuses.count("working") > 1, statuses
    # the second word of "recounted N of 64 SKUs" is N
    counted = [int(p["statusMessage"].split()[1]) for p in polls if "statusMessage" in p]
    assert counted == sorted(counted), counted
    print("last message:", polls[-1]["statusMessage"])
    print("result type:", type(result).__name__)
    report = result.structured_content
    print("skus recounted:", report["skus"])
    print("to reorder:", len(report["reorder"]))
    # the first of the products the report lists for reordering
    print("first to reorder:", "{sku}, {units} units".format(**report["reorder"][0]))


asyncio.run(main())
```

Output:

```text
statuses: working then completed
last message: recounted 64 of 64 SKUs
result type: CallToolResult
skus recounted: 64
to reorder: 5
first to reorder: KG-1018, 2 units
```

The polls show the statuses in order: working then completed. It was still `working` on more than one poll, its status messages only counted up, and the last one read "recounted 64 of 64 SKUs". The number of polls varies with the machine's speed, so the example prints none.

What came back from `Client.call_tool` was a `CallToolResult`. The report recounted 64 products and listed 5 to reorder, the first being KG-1018, 2 units. The code that made the call never saw a task, which is the point of the claim: a host written against plain tool calls, such as the one in [Build a host that works through tickets](#build-a-host), gets tasks by adding one extension to its client.

**Working rule:** Poll at the server's `pollIntervalMs`, re-read it on every reply, and stop at the first terminal status. Treat `completed` as the original call's result, `isError` and all, and `failed` as a protocol error. Hide the polling in a client extension so the rest of the host sees plain calls. When a host must survive a restart, store each task ID before the first poll, and resume from it.

## Expire and cancel tasks {#task-lifetime}

The restock report in [Poll a task and fetch its result](#poll-a-task) finished and was fetched. Not every task is. A client may crash and never come back, or a lead may close a report they no longer need, and a server that keeps every task forever runs out of storage. The extension gives a task two ways to end early: its lifetime runs out, or the client cancels it.

A **task lifetime**, in the Model Context Protocol, is how long a server says it will keep a long-running task and its result, counted from the task's creation. After that, the client may find the task gone. It is the task's `ttlMs`, counted from `createdAt`, or `null` for no limit, and the server may change it. After the TTL elapses, servers MAY mark a task `failed` at any point, and later delete it at any time. A server that has purged a task must answer a `tasks/get` for it with error -32602, Invalid Params, and it may say the task can't be found rather than that it expired ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension)). So a client can't count on a result outliving the TTL, however the task went.

Cancelling uses `tasks/cancel` with the `taskId`, and the specification says `notifications/cancelled` MUST NOT be used for it. The reply is an empty acknowledgement, and it promises nothing more: "A server is not obligated to actually stop the work; it is only obligated to acknowledge the request." The task may stay `working` for a while, and it may still end `completed` or `failed`. Once it has sent the cancel, the client may forget the task ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension)). This is cooperative cancellation, unlike chapter 6's, where closing the stream cancelled the call's work in the server ([Cancel a call the client no longer needs](#cancel-a-call)).

`lib.tasks` makes both concrete. On a `tasks/get` after the TTL, it deletes the task, stops its work, and answers -32602 with the message the specification's example uses. On `tasks/cancel`, it sets a flag and acknowledges. The tool's work reads the flag through `tasks.cancel_requested()`, and `lib.restock` checks it after each product, so the restock report stops at the end of the product it is recounting, and the task becomes `cancelled` then.

The expiry example sets a one-minute `ttlMs`, which shows expiry without a long wait. So that its output never depends on the machine's speed, it holds each report before every product, with `restock.Steps`, a gate in `lib.restock` that lets one more product start each time `allow()` is called. It starts one report that is never allowed a product, polls it, moves the fake clock 61 seconds on, and polls again. Then it starts a second report, lets it recount one product, waits for its first status message, and cancels it. It polls at once, lets the report start its next product, and polls until the task is terminal.

Example `expire-a-task` (Python 3.12.15 · cryptography 51.0.1 · httpx2 2.18.4 · mcp 2.4.1 · mcp-types 2.4.1 · pydantic 2.14.4 · starlette 1.11.2 · uvicorn 0.58.0), passing in Edition 2027.01.3:

```python
"""Show the two ways a task ends early: its time to live runs out and the server purges it, or the client cancels it and the report stops at its next check. The -32602 from the purged task and the final status of the cancelled report are the lines the prose rests on."""
import asyncio
import os

from mcp import Client
from mcp.server.mcpserver import MCPServer
from mcp.shared.exceptions import MCPError

from lib import loopback, restock, shop_api, tasks

clock = tasks.Clock()                                     # fake time: moves only when the example says so
first_steps, second_steps = restock.Steps(), restock.Steps()   # a report starts a product only when allowed
pending = [first_steps, second_steps]                     # one per call, in call order
# a task expires one minute after it was created, counted on the fake clock
server = MCPServer("shop-support", version="0.7.0",
                   extensions=[tasks.Tasks({"restock_report"}, ttl_ms=60_000, clock=clock)])


@server.tool(title="Restock report")
async def restock_report(below: int = 30) -> restock.RestockReport:
    """Recount every product's stock and list those with fewer than `below` units. Slow: runs as a task."""
    # calls arrive in order, so each report takes the next gate
    return await restock.run(below, steps=pending.pop(0))


async def main() -> None:
    with loopback.serve(shop_api.create_app()) as api_url, loopback.serve(server.streamable_http_app()) as base_url:
        os.environ.update(shop_api.server_env(api_url))
        async with Client(base_url + "/mcp", extensions=[tasks.TasksClient()]) as client:
            first = await client.session.call_tool("restock_report", allow_claimed=True)
            print("first, ttl ms:", first.ttl_ms)         # first_steps allows no product, so it stays working
            print("first, first poll:", (await tasks.get(client.session, first.task_id))["status"])
            clock.advance(61)                             # 61 seconds: past the one-minute time to live
            try:
                await tasks.get(client.session, first.task_id)
            except MCPError as error:
                print("first, 61 s later:", error.error.code, error.error.message)
            second = await client.session.call_tool("restock_report", allow_claimed=True)
            second_steps.allow()                          # product 1 only: the report then waits before product 2
            task = await tasks.poll_until(client.session, second.task_id, lambda t: "statusMessage" in t)
            print("second, before cancel:", task["status"] + ",", task["statusMessage"])
            ack = await tasks.cancel(client.session, second.task_id)
            print("cancel acknowledged, besides _meta:", ", ".join(f"{k} {v}" for k, v in ack.items() if k != "_meta"))
            print("second, right after:", (await tasks.get(client.session, second.task_id))["status"])
            second_steps.allow()                          # product 2 starts; the check after it sees the cancel
            task = await tasks.poll_until(client.session, second.task_id, lambda t: t["status"] in tasks.TERMINAL)
            print("second, finally:", task["status"] + ",", task["statusMessage"])


asyncio.run(main())
```

Output:

```text
first, ttl ms: 60000
first, first poll: working
first, 61 s later: -32602 Failed to retrieve task: Task has expired
second, before cancel: working, recounted 1 of 64 SKUs
cancel acknowledged, besides _meta: resultType complete
second, right after: working
second, finally: cancelled, stopped after 2 of 64 SKUs
```

The first task's `ttlMs` was 60000, and it was `working` on its first poll. After 61 seconds on the fake clock, `tasks/get` answered -32602 Failed to retrieve task: Task has expired. On that poll, `lib.tasks` stopped the first task's work too, and its result would have gone with it had the work finished.

The second task was working, recounted 1 of 64 SKUs when the client cancelled it. Besides the SDK's `_meta` stamp, the acknowledgement held only resultType complete: an empty result, apart from the field every result carries. A poll straight after found the task still `working`, because the cancel only set a flag and the report hadn't reached its next check. In the shop, that check comes after the current product's recount; in the example, the report was held before its second product.

The last poll found cancelled, stopped after 2 of 64 SKUs. The report recounted one more product after the cancel, then stopped, as the specification allows.

**Working rule:** Give every task a TTL that covers the longest wait you expect between the work finishing and the client fetching it, and purge after it; for the shop's restock report, that is an hour. Make long work check for cancellation at each natural step, such as each product, and clean up there. In the client, treat a cancel's acknowledgement as "asked", not "stopped", and treat -32602 from `tasks/get` as a task that is gone for good.

## Know what MCP Apps add {#mcp-apps}

Tasks change when a tool's result arrives, as [Start a task instead of waiting](#start-a-task) showed. MCP Apps is an official extension to the Model Context Protocol that shows a tool's result as an interactive page, such as a form or a sortable table, inside the application the user works in. An application that doesn't support it gets the tool's ordinary result. The extension's identifier is `io.modelcontextprotocol/ui`. A tool names a user interface in `_meta.ui.resourceUri`: a `ui://` resource, served with the MIME type `text/html;profile=mcp-app`. A host that supports Apps renders that HTML in a sandboxed iframe, and talks to it only through `postMessage`, in JSON-RPC: MCP's own methods, such as `tools/call`, plus methods whose names start with `ui/`. Through the host, the app can call the server's tools ([MCP Apps](https://modelcontextprotocol.io/extensions/apps/overview); [Apps specification](https://raw.githubusercontent.com/modelcontextprotocol/ext-apps/main/specification/2026-01-26/apps.mdx)).

A tool's `_meta.ui.visibility` says who may call it, `["model", "app"]` by default. A tool for the app alone is hidden from the model. The Apps specification puts both directions on the host: it MUST NOT include such a tool in the model's tool list, and it MUST reject an app's call to a tool whose visibility leaves out `"app"` ([Apps specification](https://raw.githubusercontent.com/modelcontextprotocol/ext-apps/main/specification/2026-01-26/apps.mdx)). A UI-enabled tool should still return meaningful text for clients that don't support the extension ([Extensions overview](https://modelcontextprotocol.io/extensions/overview)).

The Apps specification is dated 2026-01-26 and marked Stable, and its negotiation examples use the 2025 `initialize` handshake. At the pinned revision, a client declares Apps per request, like any extension ([Negotiate an extension](#negotiate-an-extension)). Unlike Tasks, Apps ships in the Python SDK, in `mcp.server.apps`. `Apps()` is the extension, `@apps.tool(resource_uri=...)` declares a UI-enabled tool, `apps.add_html_resource()` serves the HTML, and `client_supports_apps(ctx)` says whether this request's client declared Apps with the right MIME type (`mcp/server/apps.py`).

The restock report is a candidate. As an app, it could show the products to reorder as a table, with a button beside each that adds the product to the supplier order. That button would call a tool such as `add_to_supplier_order`, with a visibility of `["app"]`, so that the model never places orders on its own. The report would keep its text and structured content, so a host without Apps would read the same report as in [Poll a task and fetch its result](#poll-a-task). The book doesn't build this view, because its host loop in chapter 10 has no screen, and an Apps view needs one to render it.

MCP Apps and elicitation do different jobs. Elicitation is the server asking the user one question in the middle of a call, through the client's own form ([Ask for structured input with elicitation](#elicitation-forms)). An app is a view of a tool's result, which the server writes and the host renders.

**Working rule:** Reach for MCP Apps when a result needs more than text to act on, such as a table to sort or a choice per row, and the hosts your users run support the extension. Keep every UI-enabled tool's text result complete, so a host without Apps loses only the view. Give app-only tools a visibility of `["app"]` when the model shouldn't call them, and remember that the host enforces it, not your server.

## Choose a task, progress or a plain call {#task-or-call}

The shop now runs work three ways: a plain call, such as `get_order_status`; a call that streams progress, chapter 6's `recount_stock`; and a task, the restock report from [Poll a task and fetch its result](#poll-a-task). They differ in what the connection must survive and what the caller sees while waiting.

Progress is the difference that settles most choices. At this revision, the specification doesn't support `notifications/progress` or `notifications/message` on tasks in general ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension)). A task reports how far it has got only through its `statusMessage`, which the client reads when it polls. The restock report's "recounted 12 of 64 SKUs" is that kind of message: a string, seen only as often as the client polls, with no number a progress bar can use. Log messages are no way around it ([Replace sampling, roots and logging](#replace-deprecated-features)).

The other difference is who must support what. A plain call and progress are core protocol. A task needs both sides to implement an extension, and host support for extensions varies ([Extension support matrix](https://modelcontextprotocol.io/extensions/client-matrix)). [The Tasks overview](https://modelcontextprotocol.io/extensions/tasks/overview) lists the cases a task is for: work that outlives a connection, work that must survive a client restart, and work that already runs as a job in a queue.

Our rule of thumb, not a measurement, compares the three ways in one table.

| | Plain call | Progress | Task |
| --- | --- | --- | --- |
| Typical length | seconds | up to a few minutes | minutes or more |
| Connection must stay open | yes | yes | no |
| Caller sees while waiting | nothing | progress and total | a status message |
| Survives a client restart | no | no | yes, if the client stored the ID |
| Needs an extension | no | no | yes, on both sides |

`get_order_status` stays a plain call, because it answers in milliseconds. `recount_stock` keeps chapter 6's progress, because a lead who starts it watches a count rise and waits. The restock report becomes a task, because it runs for minutes at the API's real speed, the lead wants it later rather than watched, and a dropped connection shouldn't cost three minutes of recounting.

**Working rule:** Use a plain call when the result comes back well within every timeout between the host and the server. Use progress when the work is long, the caller waits for it on a connection you trust to stay open, and wants a number to show. Use a task when the work can outlive the connection, or when the caller wants to leave and come back. Accept that a task reports only a status message, and keep a plain-call fallback or a clear -32021 for clients without the extension.

## What goes wrong in production {#tasks-and-extensions-in-production}

The restock report in this chapter ran in one process, with tasks in memory and a fake clock. Spread across replicas, run for days and called by many users, it can fail in the ways that follow, each with a sign you can look for.

**Tasks are stored on one replica.** `lib.tasks` keeps tasks in a dictionary. Behind chapter 6's two replicas ([Run replicas without sticky sessions](#scale-without-sessions)), a `tasks/get` that reaches the other replica finds nothing and answers -32602. Store tasks where every replica can read them, such as a database or a job queue's own store, or route on the `Mcp-Name` header, which carries the task ID on every task request. You'll notice it as tasks that "expire" within seconds, at about the rate your load balancer switches replicas.

**Task IDs leak another caller's result.** A task ID can be the only thing between a caller and a stored result. Servers MUST perform authentication and authorization checks on each task-related request, the specification says, and it removed `tasks/list`, which, scoped badly, could show one caller another's task IDs ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension)). Record the caller with the task, from the token's subject once [Authorize clients with OAuth](#authorization) is in place, and refuse every `tasks/get` and `tasks/cancel` from anyone else. An input request that arrives through a task gets the same trust as one in a direct call, and no more: "A task is not a higher-trust channel."

**The SDK doesn't check the declaration for you.** In `mcp` 2.4.1, the server runner passes an extension's `resultType` through unchecked, and a note in the source says that rejecting it for clients that didn't declare the extension is still to do (`mcp/server/runner.py`). The extension must call `require_client_extension()` itself, on the call and on each of its own methods, as `lib.tasks` does. A client that didn't declare Tasks and gets a task anyway must treat the result as invalid. The SDK's client does, because without a claim for `"task"` it validates the handle as a `CallToolResult` and raises a `ValidationError`.

**Polling costs more than the work.** Thousands of clients polling every 100 milliseconds make a load of their own. Raise `pollIntervalMs` as a task runs longer, rate-limit clients that ignore it, as the specification allows, and offer `notifications/tasks` once your server can push. The sign is `tasks/get` outnumbering every other method in your traces.

**Tasks pile up.** A TTL of `null`, or one longer than any client waits, keeps every abandoned task's result. Set a TTL, purge on a schedule as well as on read, and alert on the number of stored tasks. Clients that lose task IDs on restart make the pile grow faster, so store IDs on the client before the first poll.

**Cancelled work keeps running.** A tool that never checks for cancellation runs to the end after every `tasks/cancel`, and the shop's API recounts products nobody wants. Check at each step, and log how long tasks run after a cancel.

**Clients speak the 2025-11-25 tasks.** That revision's experimental tasks used `tasks/result`, `tasks/list` and a `task` parameter on the request, and they aren't wire-compatible with the extension ([SEP-2663](https://modelcontextprotocol.io/seps/2663-tasks-extension)). A 2025-era client never declares `io.modelcontextprotocol/tasks`, so it meets the server's -32021. [Migrate a 2025-era server](#migrate-from-2025) covers the rest of the old protocol.

**The extension changes under you.** Tasks is Beta and on its way into the core protocol, and the SDK may ship its own Tasks extension in a later release. Either is an update trigger for this chapter. When the SDK ships one, replace `lib.tasks` with it and keep the shop's tool as it is, since the tool never knew it ran as a task.

**Working rule:** Move tasks' storage to where every replica can read it before they go to production, record each task's owner and check it on every task request, and set a TTL with a purge that runs on a schedule. Then watch -32602 from `tasks/get` by replica, the ratio of `tasks/get` to `tools/call`, the number of stored tasks, and how long work runs after a cancel.

## Decisions this chapter made {#tasks-and-extensions-decisions}

- The shop's restock report runs as a task, through the Tasks extension, because its work outlives a connection.
- The shop's server refuses `restock_report` with error -32021 for clients without the extension, instead of running a three-minute plain call.
- The book builds its own small Tasks extension, `lib.tasks`, on the SDK's extension framework, because `mcp` 2.4.1 ships none. It implements `tasks/get` and `tasks/cancel`, and leaves out `tasks/update` and pushed notifications.
- A task runs the tool's ordinary handler, so its result is the same `CallToolResult` a plain call returns.
- Task IDs carry 192 random bits, and every task request carries its ID in the `Mcp-Name` header.
- The client polls at the server's `pollIntervalMs` inside a client extension, so the host sees plain tool calls.
- Tasks expire one hour after they are created, and cancelling is cooperative: the restock report checks after each product.
- `recount_stock` keeps chapter 6's progress, and `get_order_status` stays a plain call.
- MCP Apps are described, not built, because the book's host loop renders no HTML. A restock view would keep the report's text, and hide its ordering tool from the model with a visibility of `["app"]`.
- In production, tasks move to storage that both of chapter 6's replicas share, and every task request is checked against the caller who started the task.
- The lesson is where the waiting goes: a task moves it off the connection and onto the server, which keeps the state, sets how long it lasts, and decides who may read it.
