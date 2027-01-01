# MCP and other standards
part: Foundations
blurb: The common plug for tools, after the big 2026 redesign. With a working server and client.

Before MCP, ten apps and ten tools needed up to a hundred custom connections. The **Model Context Protocol** is one plug shape: each app implements it once, each tool implements it once.

```dia
a 0 0 *Host app|contains the model
b 1 0 MCP client|one per server
c 2 0 MCP server|tools, resources, prompts
d 3 0 Your system|database, API
a > b
b > c : JSON-RPC
c > d
```
caption: The model never talks to the server. The host does, and the host enforces permission.

| A server offers | Who chooses to use it |
|---|---|
| **Tools**: actions | The model |
| **Resources**: data to read | The app |
| **Prompts**: ready templates | The user |

## What changed on 28 July 2026

Older tutorials are out of date. From the official changelog:

| Before | Now |
|---|---|
| `initialize` handshake first | **Gone.** Every request carries its version and capabilities |
| Sessions, with `Mcp-Session-Id` | **Gone.** Any server copy can answer any request |
| State kept in the session | The server hands out an ID; the client passes it back as a normal input |
| Server sends requests to the client mid-call | It returns `input_required`, and the client tries again with the answer |
| `ping`, `logging/setLevel` | Removed |
| Long tasks, in the core | Moved to an extension, checked with `tasks/get` |
| | New: `server/discover`; lists carry a cache lifetime |

**Why?** Sessions made servers hard to scale: each user was stuck to one machine. Without them, an ordinary load balancer works.

## A server in forty lines

{{code:mcp.py#server}}

{{code:mcp.py#client}}

The lab starts **two** copies, lists tools on one and calls a tool on the other. It works, because nothing is remembered between requests. This is a teaching version: no authentication, streaming or the other required features. Use an official SDK in real work.

## Two kinds of error

- **Protocol error**: unknown method, wrong version. The *client* handles it.
- **Tool error**: `isError: true` with a message. The *model* reads it and can try again.

Mixing these up means the model never learns why it failed.

## Running it safely

- On your machine, use stdio. Across a network, use HTTP with OAuth.
- **Never pass the user's token straight through** to another service. Each token should be meant for one receiver.
- A server from the internet is code from the internet. Its tool *descriptions* go into your model's context, so they can carry an attack. Pin versions, review changes, allow only a list.
- Check the `Origin` header on local servers, or any web page could talk to them.

## The neighbours

| Standard | Joins |
|---|---|
| **MCP** | A model with tools and data |
| **A2A** | An agent with another team's or company's agent. Version 1.0 came out in March 2026. Each agent describes itself in a JSON "agent card" |
| **AGENTS.md** | A project with any coding agent: how to build, test, and behave |
| **Skills** | A folder of instructions and scripts, loaded only when relevant |

> [!say] "MCP or a normal API?"
> If one app calls one service, I'd just write a function. MCP earns its place when several AI apps need the same tools, or when users bring their own. It doesn't replace the API. It's a thin layer on top that describes it for models, and it still needs normal authentication, limits and logs.
