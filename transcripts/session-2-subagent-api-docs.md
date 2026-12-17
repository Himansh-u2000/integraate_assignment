# Session 2, helper agent: API documentation

Exported from the Claude Code session log. Redactions: 1 e-mail address(es), 0 phone number(s), 0 third-party name(s), 0 secret(s), 0 line(s) of résumé details.

### Brief from the main session's AI to this helper · 2026-12-17 13:45:37

```
I am writing a Python client (standard library urllib only, no SDK) that calls two LLM REST APIs. Please read the official docs pages and answer each question precisely, quoting exact field names and JSON shapes. Where a page does not settle a question, say so plainly rather than guessing.

Pages to read (follow links within the same docs site if needed):
- https://ai.google.dev/gemini-api/docs/models  (and the page for "Gemini 4 Hydrogen" if one is linked)
- https://ai.google.dev/gemini-api/docs/function-calling  (REST tab)
- https://ai.google.dev/gemini-api/docs/thinking
- https://ai.google.dev/gemini-api/docs/thought-signatures
- https://ai.google.dev/api/generate-content
- https://openrouter.ai/docs/api-reference/chat-completion  (or https://openrouter.ai/docs/api/reference/overview)
- https://openrouter.ai/docs/features/tool-calling  (or the current tool-calling page)
- https://openrouter.ai/docs/features/provider-routing  (provider preferences)
- https://openrouter.ai/docs/use-cases/reasoning-tokens  (reasoning parameter)

Questions, Gemini API (generativelanguage.googleapis.com, v1beta REST):
1. The exact model code to use for "Gemini 4 Hydrogen" in the Gemini API (e.g. is it "gemini-4-hydrogen"?), and whether it is stable or preview.
2. The URL and auth header for generateContent (e.g. POST .../v1beta/models/{model}:generateContent with header x-goog-api-key).
3. The JSON shape for: systemInstruction; tools with functionDeclarations (does the schema field go in "parameters" or "parametersJsonSchema"? which JSON-schema keywords are allowed, e.g. additionalProperties, enum); toolConfig.functionCallingConfig modes.
4. How the model returns a function call (part.functionCall {name, args, id?}) and how to send the result back: the role to use ("user" or "function") and the part shape functionResponse {name, response, id?}.
5. Thought signatures: must the model's whole content (all parts, including thoughtSignature) be sent back unchanged in the next request? Anything else required for multi-turn function calling?
6. Thinking control for Gemini 4 models: is it generationConfig.thinkingConfig.thinkingLevel (which values?) or thinkingBudget? Which is valid for Gemini 4 Hydrogen? Does the docs recommend leaving temperature at its default for Gemini 3/4 models?
7. Response fields: candidates[0].content.parts, candidates[0].finishReason values, usageMetadata field names (promptTokenCount, candidatesTokenCount, thoughtsTokenCount, cachedContentTokenCount, totalTokenCount?), promptFeedback.blockReason.
8. Is there a free endpoint to check a model exists, e.g. GET /v1beta/models/{model}?
9. Data use: do the docs say the free tier may use prompts to improve products while the paid tier does not? (One sentence, with the page it is on.)

Questions, OpenRouter:
10. Chat completions URL and auth header; optional attribution headers (HTTP-Referer, X-Title / X-OpenRouter-Title).
11. Tool calling: request shape for tools, tool_choice; response shape choices[0].message.tool_calls[{id, type, function{name, arguments}}]; how to send a tool result back (role "tool", tool_call_id, content). Must the assistant message with tool_calls be sent back as-is, and are there reasoning_details fields that must be preserved between turns?
12. Provider preferences: exact fields for refusing providers that store or train on data, e.g. provider.data_collection "deny", provider.zdr true; also require_parameters, allow_fallbacks.
13. Reasoning parameter shape (reasoning: {effort: ...} or {max_tokens}, exclude) and allowed effort values.
14. Usage fields in the response (prompt_tokens, completion_tokens, total_tokens, cost?, prompt_tokens_details.cached_tokens).
15. The error body shape for HTTP errors, and how a mid-generation provider error appears (finish_reason "error"?).

Keep the answer compact: a numbered list matching the questions, with short JSON snippets.
```

### Brief from the main session's AI to this helper · 2026-12-17 13:45:37

```
<system-reminder>
Your final report is delivered through SubagentHandback: when your work is complete, call SubagentHandback({message: <your full report>}). The call ends your run, so make it your last step. Only a SubagentHandback call reaches your caller as your result; plain text you write at the end is not delivered.
</system-reminder>
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://ai.google.dev/gemini-api/docs/models",
 "prompt": "List every model code shown on this page (exact strings such as gemini-... ), their stable/preview/experimental status, and any link to a page for a \"Gemini 4\" model, including \"Hydrogen\" if present. Quote exact model codes."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://ai.google.dev/gemini-api/docs/function-calling",
 "prompt": "From the REST tab: exact JSON for tools/functionDeclarations (is the schema field \"parameters\" or \"parametersJsonSchema\"? which JSON Schema keywords are supported, e.g. additionalProperties, enum), toolConfig.functionCallingConfig mode values, how functionCall is returned (name, args, id) and how to send functionResponse back (role value, part shape, name/response/id). Also any statement about thought signatures and whether the full content must be returned. Quote exact field names."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://ai.google.dev/gemini-api/docs/thinking",
 "prompt": "Report exactly: thinkingConfig fields (thinkingLevel values and which models support them; thinkingBudget values and which models); which models each applies to, including any Gemini 3 or Gemini 4 model names; any recommendation about leaving temperature at default; usage field for thought tokens. Quote exact strings."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://ai.google.dev/gemini-api/docs/thought-signatures",
 "prompt": "Answer: must the model's full content (all parts including thoughtSignature) be sent back unchanged in the next request? Is anything else required for multi-turn function calling (parallel calls, sequential calls, where signatures appear, whether signatures on text parts matter)? Quote exact statements and field names."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://ai.google.dev/api/generate-content",
 "prompt": "Report exactly: the URL form and auth header for generateContent; systemInstruction shape; tools/toolConfig/functionCallingConfig; generationConfig.thinkingConfig; the response fields candidates[].content.parts, candidates[].finishReason enum values, usageMetadata field names (promptTokenCount, candidatesTokenCount, thoughtsTokenCount, cachedContentTokenCount, totalTokenCount), promptFeedback.blockReason. Quote exact names and enum values."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://openrouter.ai/docs/api-reference/chat-completion",
 "prompt": "Report exactly: endpoint URL, auth header, optional attribution headers (HTTP-Referer, X-Title, X-OpenRouter-Title), tools and tool_choice shape, reasoning parameter shape (effort values, max_tokens, exclude), provider preferences object fields, request-side fields. Quote exact names."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://openrouter.ai/docs/features/tool-calling",
 "prompt": "Report exactly: request shape for tools, tool_choice values, response shape choices[0].message.tool_calls, how to send a tool result back (role, tool_call_id, content), whether the assistant message with tool_calls must be sent back as-is, and any reasoning_details field that must be preserved between turns. Quote exact names."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://openrouter.ai/docs/features/provider-routing",
 "prompt": "Report exactly the provider preference fields: data_collection (values), zdr, require_parameters, allow_fallbacks, ignore, order, only, etc. Give exact JSON example for denying data-collecting providers and requiring ZDR."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://openrouter.ai/docs/use-cases/reasoning-tokens",
 "prompt": "Report exactly: the reasoning parameter shape (effort values, max_tokens, exclude, enabled), the JSON example, and any statement about response fields for reasoning (reasoning, reasoning_details). Quote exact names."
}
```

**Tool result:**

```
REDIRECT DETECTED: The URL redirects to a location that was not fetched automatically.

    Original URL: https://ai.google.dev/gemini-api/docs/function-calling
    Redirect URL (from the server's Location header — server-supplied, not verified): https://aistudio.google.com/docs/function-calling
    Status: 301 Moved Permanently
```

**Tool result:**

```
REDIRECT DETECTED: The URL redirects to a location that was not fetched automatically.

    Original URL: https://ai.google.dev/gemini-api/docs/models
    Redirect URL (from the server's Location header — server-supplied, not verified): https://aistudio.google.com/docs/models
    Status: 301 Moved Permanently
```

**Tool result:**

```
REDIRECT DETECTED: The URL redirects to a location that was not fetched automatically.

    Original URL: https://ai.google.dev/gemini-api/docs/thought-signatures
    Redirect URL (from the server's Location header — server-supplied, not verified): https://aistudio.google.com/docs/thought-signatures
    Status: 301 Moved Permanently
```

**Tool result:**

````
Fetched https://openrouter.ai/docs/features/provider-routing from a non-preapproved source (HTTP 200 OK, text/markdown, 44072 characters).
<fetched-web-content>
---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://openrouter.ai/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://openrouter.ai/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Provider Routing

> Route requests to the best provider

For Responses, Chat Completions, Messages, and the Image API, [default routing](#default-routing) uses each provider's measured price, speed, and reliability. For the Video API, see [Video provider routing](https://openrouter.ai/docs/guides/overview/multimodal/video-generation.md#provider-routing).

You can customize how your requests are routed using the `provider` object in the request body for the [Responses API](https://openrouter.ai/docs/api_reference/responses/overview.md), [Chat Completions](https://openrouter.ai/docs/api/api-reference/chat/create-a-chat-completion.md), and the [Messages API](https://openrouter.ai/docs/api/api-reference/anthropic-messages/create-a-message.md).

The Video API also accepts a `provider` object, but it doesn't support `provider.max_price` or sorting by price, latency, or throughput. See [Video provider routing](https://openrouter.ai/docs/guides/overview/multimodal/video-generation.md#provider-routing) for the supported options.

For Responses, Chat Completions, and Messages, the `provider` object can contain the following fields:

| Field | Type | Default | Description |
| - | - | - | - |
| `order` | string\[] | - | List of provider slugs to try in order (e.g. `["anthropic", "openai"]`). [Learn more](#ordering-specific-providers) |
| `allow_fallbacks` | boolean | `true` | Whether to allow backup providers when the primary is unavailable. [Learn more](#disabling-fallbacks) |
| `require_parameters` | boolean | `false` | Only use providers that support all parameters in your request. [Learn more](#requiring-providers-to-support-all-parameters) |
| `data_collection` | "allow" \| "deny" | "allow" | Control whether to use providers that may store data. [Learn more](#requiring-providers-to-comply-with-data-policies) |
| `zdr` | boolean | - | Restrict routing to only ZDR (Zero Data Retention) endpoints. [Learn more](#zero-data-retention-enforcement) |
| `enforce_distillable_text` | boolean | - | Restrict routing to only models that allow text distillation. [Learn more](#distillable-text-enforcement) |
| `only` | string\[] | - | List of provider slugs to allow for this request. [Learn more](#allowing-only-specific-providers) |
| `ignore` | string\[] | - | List of provider slugs to skip for this request. [Learn more](#ignoring-providers) |
| `quantizations` | string\[] | - | List of quantization levels to filter by (e.g. `["int4", "int8"]`). [Learn more](#quantization) |
| `sort` | string \| object | - | Sort providers by price, throughput, or latency. Can be a string (e.g. `"price"`) or an object with `by` and `partition` fields. [Learn more](#provider-sorting) |
| `preferred_min_throughput` | number \| object | - | Preferred minimum throughput (tokens/sec). Can be a number or an object with percentile cutoffs (p50, p75, p90, p99). [Learn more](#performance-thresholds) |
| `preferred_max_latency` | number \| object | - | Preferred maximum latency (seconds). Can be a number or an object with percentile cutoffs (p50, p75, p90, p99). [Learn more](#performance-thresholds) |
| `max_price` | object | - | The maximum pricing you want to pay for this request. [Learn more](#max-price) |

> [!NOTE]
>
> **Regional data residency (Business and Enterprise)**
>
> OpenRouter supports in-region routing in the EU and US on the Business and Enterprise plans. There is no provider preference or setting to turn on: send the request to `https://eu.openrouter.ai` or `https://us.openrouter.ai`, and its prompts and completions are processed entirely within that region. Learn more in the [In-Region Routing guide](https://openrouter.ai/docs/guides/features/in-region-routing.md).

## Default Routing

This section applies to Responses, Chat Completions, Messages, and the Image API. The Video API selects one eligible endpoint and does not retry on another provider if submission fails. See [Video provider routing](https://openrouter.ai/docs/guides/overview/multimodal/video-generation.md#provider-routing).

For each model in your request, OpenRouter picks a provider by comparing what a good response would actually cost you at each one, not by list price alone. Each input is measured from recent production traffic, so routing reacts within minutes when a provider gets faster, slower, or less reliable:

* **Effective price**: the price the provider actually charges, reflecting its real cache hit rate and its typical mix of input and output tokens.
* **Throughput**: end-to-end output tokens per second. A faster provider can charge more and still win your request.
* **Time to first token (TTFT)**: how long you wait before the response starts streaming.
* **Rate limits**: how often the provider rejects requests with a 429 because it is out of capacity.
* **Reliability**: how often requests fail because of the provider.
* **Quality**: whether the provider's tool calls come back well formed.

Providers close to the best share most of the traffic, and each request picks one at random, weighted by those shares. Providers far behind still get a small share, so routing notices when they improve. On top of the shares:

* A provider whose errors or 429s are far worse than the model's other providers gets no traffic until it recovers.
* Routing learns how much load each provider can take before it returns 429s, and sends the rest to other providers.
* A burst of 429s or a jump in latency briefly lowers a provider's share.

If a request fails, the retry is picked the same way from the providers that are left. Follow-up requests in a conversation stay with the same provider while its [prompt cache](https://openrouter.ai/docs/guides/best-practices/prompt-caching.md) is warm.

For more detail on each input, see [How OpenRouter Routes Traffic Between Providers](https://openrouter.ai/docs/guides/providers/traffic-routing.md).

### Image generation models

For a model that generates images, routing compares the same way, with these inputs adjusted for image generation:

* **Effective price**: the expected cost of one image request at each provider. OpenRouter prices the prompt at the provider's prompt price, then prices the model's typical text and image output tokens per request at the provider's text and image output prices. The typical output is measured across all of the model's providers, so callers that request larger images at one provider don't make that provider look more expensive.
* **Speed**: end-to-end generation time, from sending the request to receiving the finished image. Image models don't stream tokens, so throughput and time to first token don't apply separately.
* **Quality**: tool-call checks don't apply to image models.

Rate limits, reliability, the limits on top of the shares, and retries work the same way as for text models. This applies to image models whatever API carries the request, including the Image API and Chat Completions.

> [!TIP]
>
> When you send a request with `tools` or `tool_choice`, OpenRouter makes a best effort to route to providers known to support tool use. Similarly, if you set `max_output_tokens` (or `max_tokens` on Chat Completions), then OpenRouter will only route to providers that support a response of that length.

Default routing applies whenever you leave the choice of provider to OpenRouter. It is bypassed when you set `sort` (or a default provider sort in your [account settings](https://openrouter.ai/settings/preferences)), use the `:floor` or `:nitro` shortcuts, set `order`, or use your own provider key. If you set `only` or `ignore` and two or more providers remain, default routing picks among them.

## Provider Sorting

As described above, default routing balances price against throughput, latency, and reliability.

If you instead want to *explicitly* prioritize a particular provider attribute, you can include the `sort` field in the `provider` preferences. Default routing is bypassed, and the router will try providers in that order.

The three sort options are:

* `"price"`: prioritize lowest price
* `"throughput"`: prioritize highest throughput
* `"latency"`: prioritize lowest latency

```typescript title="TypeScript SDK" lines theme={null}
import { OpenRouter } from '@openrouter/sdk';

const openRouter = new OpenRouter({
  apiKey: '<OPENROUTER_API_KEY>',
});

const response = await openRouter.responses.send({
  responsesRequest: {
    model: 'meta-llama/llama-3.3-70b-instruct',
    input: 'Hello',
    provider: {
      sort: 'throughput',
    },
    stream: false,
  },
});

console.log(JSON.stringify(response, null, 2));

```

```typescript title="TypeScript (fetch)" lines theme={null}
const response = await fetch('https://openrouter.ai/api/v1/responses', {
  method: 'POST',
  headers: {
    'Authorization': 'Bearer <OPENROUTER_API_KEY>',
    'HTTP-Referer': '<YOUR_SITE_URL>',
    'X-OpenRouter-Title': '<YOUR_SITE_NAME>',
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: 'meta-llama/llama-3.3-70b-instruct',
    input: 'Hello',
    provider: {
      sort: 'throughput',
    },
  }),
});

const data = await response.json();
console.log(JSON.stringify(data, null, 2));

```

```python title="Python" lines theme={null}
import requests
import json

headers = {
  'Authorization': 'Bearer <OPENROUTER_API_KEY>',
  'HTTP-Referer': '<YOUR_SITE_URL>',
  'X-OpenRouter-Title': '<YOUR_SITE_NAME>',
  'Content-Type': 'application/json',
}

response = requests.post('https://openrouter.ai/api/v1/responses', headers=headers, json={
  'model': 'meta-llama/llama-3.3-70b-instruct',
  'input': 'Hello',
  'provider': {
    'sort': 'throughput',
  },
})

print(json.dumps(response.json(), indent=2))

```

```go title="Go" lines theme={null}
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
)

func main() {
	body, _ := json.Marshal(map[string]any{
		"model": "meta-llama/llama-3.3-70b-instruct",
		"input": "Hello",
		"provider": map[string]any{
			"sort": "throughput",
		},
		"stream": false,
	})

	req, _ := http.NewRequest("POST", "https://openrouter.ai/api/v1/responses", bytes.NewReader(body))
	req.Header.Set("Authorization", "Bearer "+os.Getenv("OPENROUTER_API_KEY"))
	req.Header.Set("Content-Type", "application/json")

	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		log.Fatal(err)
	}
	defer resp.Body.Close()

	data, _ := io.ReadAll(resp.Body)
	var out bytes.Buffer
	if err := json.Indent(&out, data, "", "  "); err != nil {
		log.Fatalf("%s: %s", resp.Status, data)
	}
	fmt.Println(out.String())
}

```

```bash title="cURL" lines theme={null}
curl https://openrouter.ai/api/v1/responses \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -d '{
  "model": "meta-llama/llama-3.3-70b-instruct",
  "input": "Hello",
  "provider": {
    "sort": "throughput"
  },
  "stream": false
}'

```

The remaining examples below show the JSON request body for `POST https://openrouter.ai/api/v1/responses` (the same `provider` object works on Chat Completions and Messages); pass it using any of the clients above.

To *always* prioritize low prices instead of using default routing, set `sort` to `"price"`.

To *always* prioritize low latency instead of using default routing, set `sort` to `"latency"`.

## Nitro Shortcut

You can append `:nitro` to any model slug as a shortcut to sort by throughput. In addition to the throughput sort, `:nitro` makes [priority service tier](https://openrouter.ai/docs/guides/features/service-tiers.md) endpoints eligible for the request, so it is a superset of setting `provider.sort` to `"throughput"` (which only sorts). `:nitro` is a [routing variant](https://openrouter.ai/docs/guides/routing/model-variants/overview.md): it is not a separate entry in the models API, and the model's metadata is the base model's. See the [Nitro variant docs](https://openrouter.ai/docs/guides/routing/model-variants/nitro.md) for details.

```json title="Request body" theme={null}
{
  "model": "meta-llama/llama-3.3-70b-instruct:nitro",
  "input": "Hello",
  "stream": false
}
```

## Floor Price Shortcut

You can append `:floor` to any model slug as a shortcut to sort by price. In addition to the price sort, `:floor` makes [flex service tier](https://openrouter.ai/docs/guides/features/service-tiers.md) endpoints eligible for the request, so it is a superset of setting `provider.sort` to `"price"` (which only sorts). `:floor` is a [routing variant](https://openrouter.ai/docs/guides/routing/model-variants/overview.md): it is not a separate entry in the models API, and the model's metadata is the base model's. See the [Floor variant docs](https://openrouter.ai/docs/guides/routing/model-variants/floor.md) for details.

```json title="Request body" theme={null}
{
  "model": "meta-llama/llama-3.3-70b-instruct:floor",
  "input": "Hello",
  "stream": false
}
```

## Advanced Sorting with Partition

When using [model fallbacks](https://openrouter.ai/docs/guides/routing/model-fallbacks.md), the `sort` field can be specified as an object with additional options to control how endpoints are sorted across multiple models.

| Field | Type | Default | Description |
| - | - | - | - |
| `sort.by` | string | - | The sorting strategy: `"price"`, `"throughput"`, or `"latency"`. |
| `sort.partition` | string | `"model"` | How to group endpoints for sorting: `"model"` (default) or `"none"`. |

By default, when you specify multiple models (fallbacks), OpenRouter groups endpoints by model before sorting. This means the primary model's endpoints are always tried first, regardless of their performance characteristics. Setting `partition` to `"none"` removes this grouping, allowing endpoints to be sorted globally across all models.

To explicitly use the default behavior, set `partition: "model"`. For more details on how model fallbacks work, see [Model Fallbacks](https://openrouter.ai/docs/guides/routing/model-fallbacks.md).

> [!NOTE]
>
> `preferred_max_latency` and `preferred_min_throughput` do *not* guarantee you will get a provider or model with this performance level. However, providers and models that hit your thresholds will be preferred. Specifying these preferences should therefore never prevent your request from being executed. This is different than `max_price`, which prevents your request from running when no endpoint is within your price limits.

### Use Case 1: Route to the Highest Throughput or Lowest Latency Model

When you have multiple acceptable models and want to use whichever has the best performance right now, use `partition: "none"` with throughput or latency sorting. This is useful when you care more about speed than using a specific model.

```json title="Request body" theme={null}
{
  "models": [
    "anthropic/claude-sonnet-4.5",
    "openai/gpt-5-mini",
    "google/gemini-3-flash-preview"
  ],
  "input": "Hello",
  "provider": {
    "sort": {
      "by": "throughput",
      "partition": "none"
    }
  }
}
```

In this example, OpenRouter will route to whichever endpoint across all three models currently has the highest throughput, rather than always trying Claude first.

## Performance Thresholds

You can set minimum throughput or maximum latency thresholds to filter endpoints. Endpoints that don't meet these thresholds are deprioritized (moved to the end of the list) rather than excluded entirely.

| Field | Type | Default | Description |
| - | - | - | - |
| `preferred_min_throughput` | number \| object | - | Preferred minimum throughput in tokens per second. Can be a number (applies to p50) or an object with percentile cutoffs. |
| `preferred_max_latency` | number \| object | - | Preferred maximum latency in seconds. Can be a number (applies to p50) or an object with percentile cutoffs. |

### How Percentiles Work

OpenRouter tracks latency and throughput metrics for each model and provider using percentile statistics calculated over a rolling 5-minute window. The available percentiles are:

* **p50** (median): 50% of requests perform better than this value
* **p75**: 75% of requests perform better than this value
* **p90**: 90% of requests perform better than this value
* **p99**: 99% of requests perform better than this value

Higher percentiles (like p90 or p99) give you more confidence about worst-case performance, while lower percentiles (like p50) reflect typical performance. For example, if a model and provider has a p90 latency of 2 seconds, that means 90% of requests complete in under 2 seconds.

When you specify multiple percentile cutoffs, all specified cutoffs must be met for a model and provider to be in the preferred group. This allows you to set both typical and worst-case performance requirements.

### When to Use Percentile Preferences

Percentile-based routing is useful when you need predictable performance characteristics:

* **Real-time applications**: Use p90 or p99 latency thresholds to ensure consistent response times for user-facing features
* **Batch processing**: Use p50 throughput thresholds when you care more about average performance than worst-case scenarios
* **SLA compliance**: Use multiple percentile cutoffs to ensure providers meet your service level agreements across different performance tiers
* **Cost optimization**: Combine with `sort: "price"` to get the cheapest provider that still meets your performance requirements

### Use Case 2: Find the Cheapest Model Meeting Performance Requirements

Combine `partition: "none"` with performance thresholds to find the cheapest option across multiple models that meets your performance requirements. This is useful when you have a performance floor but want to minimize costs.

```json title="Request body" theme={null}
{
  "models": [
    "anthropic/claude-sonnet-4.5",
    "openai/gpt-5-mini",
    "google/gemini-3-flash-preview"
  ],
  "input": "Hello",
  "provider": {
    "sort": {
      "by": "price",
      "partition": "none"
    },
    "preferred_min_throughput": {
      "p90": 50
    }
  }
}
```

In this example, OpenRouter will find the cheapest model and provider across all three models that has at least 50 tokens/second throughput at the p90 level (meaning 90% of requests achieve this throughput or better). Models and providers below this threshold are still available as fallbacks if all preferred options fail.

You can also use `preferred_max_latency` to set a maximum acceptable latency:

```json title="Request body" theme={null}
{
  "models": [
    "anthropic/claude-sonnet-4.5",
    "openai/gpt-5-mini"
  ],
  "input": "Hello",
  "provider": {
    "sort": {
      "by": "price",
      "partition": "none"
    },
    "preferred_max_latency": {
      "p90": 3
    }
  }
}
```

### Example: Using Multiple Percentile Cutoffs

You can specify multiple percentile cutoffs to set both typical and worst-case performance requirements. All specified cutoffs must be met for a model and provider to be in the preferred group.

```json title="Request body" theme={null}
{
  "model": "deepseek/deepseek-v3.2",
  "input": "Hello",
  "provider": {
    "preferred_max_latency": {
      "p50": 1,
      "p90": 3,
      "p99": 5
    },
    "preferred_min_throughput": {
      "p50": 100,
      "p90": 50
    }
  }
}
```

### Use Case 3: Maximize BYOK Usage Across Models

If you use [Bring Your Own Key (BYOK)](https://openrouter.ai/docs/guides/overview/auth/byok.md) and want to maximize usage of your own API keys, `partition: "none"` can help. When your primary model doesn't have a BYOK provider available, OpenRouter can route to a fallback model that does support BYOK.

```json title="Request body" theme={null}
{
  "models": [
    "anthropic/claude-sonnet-4.5",
    "openai/gpt-5-mini",
    "google/gemini-3-flash-preview"
  ],
  "input": "Hello",
  "provider": {
    "sort": {
      "by": "price",
      "partition": "none"
    }
  }
}
```

In this example, if you have a BYOK key configured for OpenAI but not for Anthropic, OpenRouter can route to the GPT-5 mini endpoint using your own key even though Claude is listed first. Without `partition: "none"`, the router would always try Claude's endpoints first before falling back to GPT-5 mini.

> [!NOTE]
>
> BYOK endpoints are automatically prioritized when you have API keys configured for a provider and the request sets no `order`. The `partition: "none"` setting allows this prioritization to work across model boundaries. A request that sets `order` is routed in that order, with your BYOK endpoint tried first within each provider you name; see [BYOK with Provider Ordering](https://openrouter.ai/docs/guides/overview/auth/byok.md#byok-with-provider-ordering).

## Ordering Specific Providers

You can set the providers that OpenRouter will prioritize for your request using the `order` field.

| Field | Type | Default | Description |
| - | - | - | - |
| `order` | string\[] | - | List of provider slugs to try in order (e.g. `["anthropic", "openai"]`). |

The router will prioritize providers in this list, and in this order, for the model you're using. The order also outranks the priority your [BYOK keys](https://openrouter.ai/docs/guides/overview/auth/byok.md#byok-with-provider-ordering) would otherwise get: within each provider you name, your own key is tried before OpenRouter's shared capacity. If you don't set this field, the router uses [default routing](#default-routing).

> [!TIP]
>
> You can use the copy button next to provider names on model pages to get the exact provider slug, including any variants like "/turbo". See [Targeting Specific Provider Endpoints](#targeting-specific-provider-endpoints) for details.

OpenRouter will try them one at a time and proceed to other providers if none are operational. If you don't want to allow any other public providers, you should [disable fallbacks](#disabling-fallbacks) as well. Private endpoints you have access to stay eligible, as described in [Disabling Fallbacks](#disabling-fallbacks).

### Example: Specifying providers with fallbacks

This example skips over OpenAI (which doesn't host Mistral Small 3.2), tries DeepInfra, and then falls back to the normal list of providers on OpenRouter:

```json title="Request body" theme={null}
{
  "model": "mistralai/mistral-small-3.2-24b-instruct",
  "input": "Hello",
  "provider": {
    "order": [
      "openai",
      "deepinfra"
    ]
  },
  "stream": false
}
```

### Example: Specifying providers with fallbacks disabled

Here's an example with `allow_fallbacks` set to `false` that skips over OpenAI (which doesn't host Mistral Small 3.2), tries DeepInfra, and then fails if DeepInfra fails:

```json title="Request body" theme={null}
{
  "model": "mistralai/mistral-small-3.2-24b-instruct",
  "input": "Hello",
  "provider": {
    "order": [
      "openai",
      "deepinfra"
    ],
    "allow_fallbacks": false
  },
  "stream": false
}
```

## Targeting Specific Provider Endpoints

Each provider on OpenRouter may host multiple endpoints for the same model, such as a default endpoint and a specialized "turbo" endpoint, or region-specific endpoints like `google-vertex/us-east5`. To target a specific endpoint, you can use the copy button next to the provider name on the model detail page to obtain the exact provider slug.

### Base Slug Matching

When you use a base provider slug (e.g. `"google-vertex"`) in any provider routing field (`order`, `only`, or `ignore`), it matches **all** eligible endpoints for that provider, including any variants or regions. For example, `"google-vertex"` matches `google-vertex`, `google-vertex/us-east5`, `google-vertex/us-central1`, and so on. A base slug does not by itself opt into a [service tier endpoint](https://openrouter.ai/docs/guides/features/service-tiers.md) (e.g. `openai/fast`, `google-vertex/flex`); select one with the `service_tier` parameter or its tier-suffixed slug. Tier endpoints already in the routing pool, such as priority endpoints of open-weight models, do match their base slug.

To target a **specific** variant or region, use the full slug including the suffix (e.g. `"google-vertex/us-east5"` or `"deepinfra/turbo"`). When a provider serves the same variant from more than one region, the region follows the variant as its own segment (e.g. `"baseten/fp4/us"`); the variant slug alone (`"baseten/fp4"`) still matches every region of it.

Every endpoint slug has the shape `provider[/variant][/region][/tier]`, with each segment present only when the endpoint needs it: the variant (a quantization such as `fp4`, or a provider-specific label such as `zdr`), then the region, then the [service tier](https://openrouter.ai/docs/guides/features/service-tiers.md) in the provider's spelling (for example, `priority`, `fast`, `turbo`, `flex`, or `ultrafast`), always last. A tier endpoint's slug is therefore its standard sibling's slug plus the tier (`google-vertex/global` and `google-vertex/global/priority`, `baseten/fp4/us` and `baseten/fp4/us/priority`), and dropping a trailing segment matches every endpoint that shares the remaining prefix, except that dropping the tier never matches a tier endpoint.

| Slug in request | What it matches |
| - | - |
| `"google-vertex"` | All Google Vertex endpoints (every region) |
| `"google-vertex/us-east5"` | Only the `us-east5` region endpoint |
| `"deepinfra"` | All DeepInfra endpoints (for example, fp8 and turbo) |
| `"deepinfra/turbo"` | Only the DeepInfra turbo endpoint |

### Example: Targeting a specific endpoint variant

For example, DeepInfra offers Gemma 4 31B through multiple endpoints, including:

* FP8 endpoint with slug `deepinfra/fp8`
* Turbo endpoint with slug `deepinfra/turbo`

By copying the exact provider slug and using it in your request's `order` array, you can ensure your request is routed to the specific endpoint you want:

```json title="Request body" theme={null}
{
  "model": "google/gemma-4-31b-it",
  "input": "Hello",
  "provider": {
    "order": [
      "deepinfra/turbo"
    ],
    "allow_fallbacks": false
  },
  "stream": false
}
```

This approach is especially useful when you want to consistently use a specific variant of a model from a particular provider.

> [!TIP]
>
> To route to **all** endpoints of a provider (across all regions and variants), just use the base slug without a suffix. For example, `"google-vertex"` will route across all Vertex AI regions.

## Requiring Providers to Support All Parameters

You can restrict requests only to providers that support all parameters in your request using the `require_parameters` field.

| Field | Type | Default | Description |
| - | - | - | - |
| `require_parameters` | boolean | `false` | Only use providers that support all parameters in your request. |

With the default routing strategy, providers that don't support all the [LLM parameters](https://openrouter.ai/docs/api_reference/parameters.md) specified in your request can still receive the request, but will ignore unknown parameters. When you set `require_parameters` to `true`, the request won't even be routed to that provider.

### Default parameter preferences

Even when `require_parameters` is `false`, a small set of parameters is used as a soft preference when choosing between providers of the same model: `tools`, the response format (`text.format` on the Responses API, `response_format` on Chat Completions, including structured outputs), and `verbosity`. If some of a model's providers support one of these parameters and others don't, the request is only routed to the supporting providers. If none of a model's providers support the parameter, the request is still routed to that model and the parameter is ignored — this preference never removes a model from your request's candidate list (such as the [`models` fallback list](https://openrouter.ai/docs/guides/routing/model-fallbacks)).

### Example: Excluding providers that don't support JSON formatting

For example, to only use providers that support JSON formatting:

```json title="Request body" theme={null}
{
  "model": "mistralai/mistral-small-3.2-24b-instruct",
  "input": "Hello",
  "provider": {
    "require_parameters": true
  },
  "text": {
    "format": {
      "type": "json_object"
    }
  },
  "stream": false
}
```

## Requiring Providers to Comply with Data Policies

You can restrict requests only to providers that comply with your data policies using the `data_collection` field.

| Field | Type | Default | Description |
| - | - | - | - |
| `data_collection` | "allow" \| "deny" | "allow" | Control whether to use providers that may store data. |

* `allow`: (default) allow providers which store user data non-transiently and may train on it
* `deny`: use only providers which do not collect user data

Some model providers may log prompts, so we display them with a **Data Policy** tag on model pages. This is not a definitive source of third party data policies, but represents our best knowledge.

> [!TIP]
>
> **Account-Wide Data Policy Filtering**
>
> This is also available as an account-wide setting in [your privacy settings](https://openrouter.ai/settings/privacy). You can disable third party model providers that store inputs for training.

### Example: Excluding providers that don't comply with data policies

To exclude providers that don't comply with your data policies, set `data_collection` to `deny`:

```json title="Request body" theme={null}
{
  "model": "mistralai/mistral-small-3.2-24b-instruct",
  "input": "Hello",
  "provider": {
    "data_collection": "deny"
  },
  "stream": false
}
```

## Zero Data Retention Enforcement

You can enforce Zero Data Retention (ZDR) on a per-request basis using the `zdr` parameter, ensuring your request only routes to ZDR endpoints, or to Safety Retention endpoints if your settings allow them.

| Field | Type | Default | Description |
| - | - | - | - |
| `zdr` | boolean | - | Restrict routing to only ZDR (Zero Data Retention) endpoints. |

When `zdr` is set to `true`, the request will only be routed to ZDR endpoints. Safety Retention endpoints (which may retain prompts and responses from any request, only to prevent abuse, and don't train on them) are also eligible unless your privacy settings or guardrail are set to **ZDR only**. See [Allowing or excluding Safety Retention](https://openrouter.ai/docs/guides/features/zdr.md#allowing-or-excluding-safety-retention). When `zdr` is `false` or not provided, it has no effect on routing.

`zdr` filters model inference endpoints. The [Advisor](https://openrouter.ai/docs/guides/features/server-tools/advisor.md) and [Subagent](https://openrouter.ai/docs/guides/features/server-tools/subagent.md) server tools forward your `provider` preferences, including `zdr`, to their inner generations. Tool backends are not filtered by `zdr`. See [Privacy and regional availability](https://openrouter.ai/docs/guides/features/server-tools.md#privacy-and-regional-availability).

> [!TIP]
>
> **Per-Model-Group and Account-Wide ZDR**
>
> ZDR can also be enforced per model group (Anthropic, OpenAI, Google, SpaceXSI, and all other models) in your [privacy settings](https://openrouter.ai/settings/privacy) or via [guardrails](https://openrouter.ai/docs/guides/features/guardrails.md). The per-request `zdr` parameter operates as an "OR" with your account-wide and guardrail ZDR settings — if any of them is enabled, ZDR enforcement is applied. The request-level parameter can only ensure ZDR is enabled, not override account-wide or guardrail enforcement. See [Zero Data Retention](https://openrouter.ai/docs/guides/features/zdr.md#per-model-group-zdr-enforcement) for details.

### Example: Enforcing ZDR for a specific request

To ensure a request only uses ZDR endpoints, set `zdr` to `true`:

```json title="Request body" theme={null}
{
  "model": "openai/gpt-5-mini",
  "input": "Hello",
  "provider": {
    "zdr": true
  },
  "stream": false
}
```

This is useful for customers who don't want to globally enforce ZDR but need to ensure specific requests only route to ZDR endpoints.

## Distillable Text Enforcement

You can enforce distillable text filtering on a per-request basis using the `enforce_distillable_text` parameter, ensuring your request only routes to models where the author has allowed text distillation.

| Field | Type | Default | Description |
| - | - | - | - |
| `enforce_distillable_text` | boolean | - | Restrict routing to only models that allow text distillation. |

When `enforce_distillable_text` is set to `true`, the request will only be routed to models where the author has explicitly enabled text distillation. When `enforce_distillable_text` is `false` or not provided, it has no effect on routing.

This parameter is useful for applications that need to ensure their requests only use models that allow text distillation for training purposes, such as when building datasets for model fine-tuning or distillation workflows.

### Example: Enforcing distillable text for a specific request

To ensure a request only uses models that allow text distillation, set `enforce_distillable_text` to `true`:

```json title="Request body" theme={null}
{
  "model": "meta-llama/llama-3.3-70b-instruct",
  "input": "Hello",
  "provider": {
    "enforce_distillable_text": true
  },
  "stream": false
}
```

## Disabling Fallbacks

To stop OpenRouter from falling back to other providers, you can disable fallbacks. Without `order`, the request is served only by the top-ranked provider.

This is combined with the `order` field from [Ordering Specific Providers](#ordering-specific-providers) to restrict the providers that OpenRouter will prioritize to just your chosen list.

> [!NOTE]
>
> When you disable fallbacks and set a non-empty `order`, private endpoints you have access to stay eligible even if their provider isn't in `order`. OpenRouter tries the providers in `order` first, then your private endpoints, and no other public providers. If your organization has access to a private model, every endpoint of that model counts as a private endpoint, so all of them stay eligible. Without `order`, disabling fallbacks keeps only the top-ranked endpoint, and private endpoints get no exception. For details, see [Private endpoints and disabled fallbacks](https://openrouter.ai/docs/guides/routing/private-endpoints.md#private-endpoints-and-disabled-fallbacks).

```json title="Request body" theme={null}
{
  "model": "meta-llama/llama-3.3-70b-instruct",
  "input": "Hello",
  "provider": {
    "allow_fallbacks": false
  },
  "stream": false
}
```

## Allowing Only Specific Providers

You can allow only specific providers for a request by setting the `only` field in the `provider` object.

| Field | Type | Default | Description |
| - | - | - | - |
| `only` | string\[] | - | List of provider slugs to allow for this request. |

If two or more of the allowed providers can serve the model, [default routing](#default-routing) picks among them.

> [!WARNING]
>
> Only allowing some providers may significantly reduce fallback options and limit request recovery.

> [!TIP]
>
> **Account-Wide Allowed Providers**
>
> You can allow providers for all account requests in your [privacy settings](https://openrouter.ai/settings/privacy). This configuration applies to all API requests and chatroom messages.
>
> Note that when you allow providers for a specific request, both restrictions apply: your account-wide allowed providers act as the ceiling, and the request's `only` list narrows within it. If no provider satisfies both, the request fails with a 404.

### Example: Allowing Azure for a request calling GPT-5 mini

Here's an example that will only use Azure for a request calling GPT-5 mini:

```json title="Request body" theme={null}
{
  "model": "openai/gpt-5-mini",
  "input": "Hello",
  "provider": {
    "only": [
      "azure"
    ]
  },
  "stream": false
}
```

## Ignoring Providers

You can ignore providers for a request by setting the `ignore` field in the `provider` object.

| Field | Type | Default | Description |
| - | - | - | - |
| `ignore` | string\[] | - | List of provider slugs to skip for this request. |

If two or more providers remain, [default routing](#default-routing) picks among them.

> [!WARNING]
>
> Ignoring multiple providers may significantly reduce fallback options and limit request recovery.

> [!TIP]
>
> **Account-Wide Ignored Providers**
>
> You can ignore providers for all account requests in your [privacy settings](https://openrouter.ai/settings/privacy). This configuration applies to all API requests and chatroom messages.
>
> Note that when you ignore providers for a specific request, the list of ignored providers is merged with your account-wide ignored providers.

### Example: Ignoring DeepInfra for a request calling Llama 3.3 70b

Here's an example that will ignore DeepInfra for a request calling Llama 3.3 70b:

```json title="Request body" theme={null}
{
  "model": "meta-llama/llama-3.3-70b-instruct",
  "input": "Hello",
  "provider": {
    "ignore": [
      "deepinfra"
    ]
  },
  "stream": false
}
```

> [card] [Control provider routing in OpenRouter Learn](https://learn.openrouter.ai/courses/control-routing/provider-selection)
>
> Learn how to configure request-level provider routing alongside workspace defaults and Zero Data Retention, with a short quiz to test your setup. Takes 9 minutes.

## Quantization

Quantization reduces model size and computational requirements while aiming to preserve performance. Most LLMs today use FP16 or BF16 for training and inference, cutting memory requirements in half compared to FP32. Some optimizations use FP8 or quantization to reduce size further (e.g., INT8, INT4).

| Field | Type | Default | Description |
| - | - | - | - |
| `quantizations` | string\[] | - | List of quantization levels to filter by (e.g. `["int4", "int8"]`). [Learn more](#quantization) |

> [!WARNING]
>
> Quantized models may exhibit degraded performance for certain prompts, depending on the method used.

Providers can support various quantization levels for open-weight models.

### Quantization Levels

By default, requests use [default routing](#default-routing) across all available providers. To filter providers by quantization level, specify the `quantizations` field in the `provider` parameter with the following values:

* `int4`: Integer (4 bit)
* `int8`: Integer (8 bit)
* `fp4`: Floating point (4 bit), including `mxfp4` or `nvfp4`
* `mxfp4`: Microscaling floating point (4 bit)
* `nvfp4`: NVIDIA floating point (4 bit)
* `fp6`: Floating point (6 bit)
* `fp8`: Floating point (8 bit), including `mxfp8`
* `mxfp8`: Microscaling floating point (8 bit)
* `fp16`: Floating point (16 bit)
* `bf16`: Brain floating point (16 bit)
* `fp32`: Floating point (32 bit)
* `unknown`: Unknown

### Example: Requesting FP8 Quantization

Here's an example that will only use providers that support FP8 quantization:

```json title="Request body" theme={null}
{
  "model": "meta-llama/llama-3.1-8b-instruct",
  "input": "Hello",
  "provider": {
    "quantizations": [
      "fp8"
    ]
  },
  "stream": false
}
```

### Max Price

To filter providers by price, specify the `max_price` field in the `provider` parameter with a JSON object specifying the highest provider pricing you will accept.

For example, the value `{"prompt": 1, "completion": 2}` will route to any provider with a price of `<= $1/m` prompt tokens, and `<= $2/m` completion tokens or less.

Some providers support per request pricing, in which case you can use the `request` attribute of max\_price. Lastly, `image` is also available, which specifies the max price per image you will accept.

We treat endpoints that don't list a per-request price as having a per-request price of 0, so `max_price.request` never filters them out, even when you set it to 0. `max_price.request` limits only the per-request fee, not token charges.

Practically, this field is often combined with a provider `sort` to express, for example, "Use the provider with the highest throughput, as long as it doesn't cost more than `$x/m` tokens."

## Provider-Specific Headers

Some providers support beta features that can be enabled through special headers. OpenRouter allows you to pass through certain provider-specific beta headers when making requests.

### Anthropic Beta Features

When using Anthropic models (Claude), you can request specific beta features by including the `x-anthropic-beta` header in your request. OpenRouter will pass through supported beta features to Anthropic.

#### Supported Beta Features

| Feature | Header Value | Description |
| - | - | - |
| Interleaved Thinking | `interleaved-thinking-2025-05-14` | Allows Claude's thinking/reasoning to be interleaved with regular output, rather than appearing as a single block |
| Structured Outputs | `structured-outputs-2025-11-13` | Enables the strict tool use feature for supported Claude models, validating tool parameters against your schema to ensure correctly-typed arguments |

> [!NOTE]
>
> OpenRouter manages some Anthropic features automatically:
>
> * **Prompt caching and extended context** are enabled based on model capabilities
> * **Structured outputs for JSON schema response format** (`text.format.type: "json_schema"`, or `response_format.type: "json_schema"` on Chat Completions) — the header is automatically applied
> * **Fine-grained tool streaming** — for every streamed request (`stream: true`) that includes user-defined tools, OpenRouter sets `eager_input_streaming: true` on each tool so Anthropic emits tool arguments as a sequence of incremental chunks rather than buffering them. This matches the streaming behavior already exposed by other providers. See [Anthropic's fine-grained tool streaming docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/fine-grained-tool-streaming) for details.
>
> For **strict tool use** (`strict: true` on tools), you must explicitly pass the `structured-outputs-2025-11-13` header. Without this header, OpenRouter will strip the `strict` field and route normally.

OpenRouter keeps an allowlist of other `x-anthropic-beta` values for each provider and forwards only the values on the list for the provider that serves the request. Providers that serve Anthropic's Messages API directly have the longest list, and Google Vertex and Amazon Bedrock receive only the values they accept. OpenRouter drops every other value, and some values it recognizes are withheld on purpose.

#### Example: Enabling Interleaved Thinking

```bash title="cURL" theme={null}
curl -sN https://openrouter.ai/api/v1/responses \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -H "Content-Type: application/json" \
  -H "x-anthropic-beta: interleaved-thinking-2025-05-14" \
  -d '{
    "model": "anthropic/claude-sonnet-4.5",
    "input": "Solve this step by step: What is 15% of 240?",
    "reasoning": {
      "effort": "medium"
    },
    "stream": true
  }'
```

#### Combining Multiple Beta Features

You can enable multiple beta features by separating them with commas:

```bash lines theme={null}
x-anthropic-beta: interleaved-thinking-2025-05-14,structured-outputs-2025-11-13
```

> [!WARNING]
>
> Beta features are experimental and may change or be deprecated by Anthropic. Check [Anthropic's documentation](https://docs.anthropic.com/en/api/beta-features) for the latest information on available beta features.

## Terms of Service

You can view the terms of service for each provider below. You may not violate the terms of service or policies of third-party providers that power the models on OpenRouter.

</fetched-web-content>
````

**Tool result:**

````
Fetched https://openrouter.ai/docs/use-cases/reasoning-tokens from a non-preapproved source (HTTP 200 OK, text/markdown, 38155 characters).
<fetched-web-content>
---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://openrouter.ai/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://openrouter.ai/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Reasoning Tokens

For models that support it, the OpenRouter API can return **Reasoning Tokens**, also known as thinking tokens. OpenRouter normalizes the different ways of customizing the amount of reasoning tokens that the model will use, providing a unified interface across different providers.

Reasoning tokens provide a transparent look into the reasoning steps taken by a model. Reasoning tokens are considered output tokens and charged accordingly. On most providers they also count against the request's `max_output_tokens`; see [Reasoning tokens and max\_output\_tokens](#reasoning-tokens-and-max_tokens).

Reasoning tokens are included in the response by default if the model decides to output them. The examples on this page use the [Responses API](https://openrouter.ai/docs/api_reference/responses/overview.md), where reasoning tokens appear as `reasoning` items in the response `output` array. On Chat Completions they appear in the `reasoning` field of each message, and `reasoning.exclude` can omit them.

> [!NOTE]
>
> **Some reasoning models do not return their reasoning tokens**
>
> While most models and providers make reasoning tokens available in the response, some (like the OpenAI o-series) do not.

## Controlling Reasoning Tokens

You can control reasoning tokens in your requests using the `reasoning` parameter. `effort`, `max_tokens`, and `enabled` work the same way on the Responses and Chat Completions APIs; `exclude` is a Chat Completions-only option (see [Excluding Reasoning Tokens](#excluding-reasoning-tokens-chat-completions-only)):

```json lines theme={null}
{
  "model": "your-model",
  "input": "...",
  "reasoning": {
    // One of the following (not both):
    "effort": "high", // Can be "max", "xhigh", "high", "medium", "low", "minimal" or "none" (OpenAI-style)
    "max_tokens": 2000, // Specific token limit (Anthropic-style)

    // Or enable reasoning with the default parameters:
    "enabled": true // Default: inferred from `effort` or `max_tokens`
  }
}
```

The `reasoning` config object consolidates settings for controlling reasoning strength across different models. See the Note for each option below to see which models are supported and how other models will behave.

### Reasoning tokens and max\_output\_tokens

> [!WARNING]
>
> **Reasoning tokens count against `max_output_tokens`**
>
> On most providers, the request's `max_output_tokens` limit applies to reasoning and visible output combined. If the limit is small enough that the model spends all of it reasoning, the response returns `status: "incomplete"` with `incomplete_details.reason: "max_output_tokens"` and no `message` item in `output`, and the reasoning tokens are still billed.

To detect this case, subtract `usage.output_tokens_details.reasoning_tokens` from `usage.output_tokens`. The difference is the number of visible output tokens, and it is 0 or near 0 when reasoning consumed the budget.

To avoid it, set `max_output_tokens` well above the expected reasoning length, or cap reasoning with `reasoning.max_tokens` or a lower `reasoning.effort`. For Anthropic models, `max_output_tokens` must be strictly higher than the reasoning budget; see [Anthropic Models with Reasoning Tokens](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-providers.md#anthropic-models-with-reasoning-tokens).

On Chat Completions (`/api/v1/chat/completions`), the same budget is `max_tokens` (or `max_completion_tokens`, which shares the same budget). If the model spends all of it reasoning, the response returns `finish_reason: "length"` with an empty `content`, and the reasoning tokens are still billed. With `reasoning.exclude: true` the `reasoning` field is omitted as well, so the response carries no text at all and the only signal left is `finish_reason` plus `usage`. To detect this case, subtract `usage.completion_tokens_details.reasoning_tokens` from `usage.completion_tokens`. For example, a request with `max_tokens: 300` that returns `completion_tokens: 302` and `reasoning_tokens: 301` produced a single visible token.

### Discovering per-model reasoning options

Each model in [`GET /api/v1/models`](https://openrouter.ai/docs/api/api-reference/models/list-all-models-and-their-properties) may include a `reasoning` object describing which effort levels it accepts and whether reasoning is mandatory:

```json lines theme={null}
{
  "id": "google/gemini-3.5-flash",
  "reasoning": {
    "supported_efforts": ["high", "medium", "low", "minimal"],
    "default_effort": "medium",
    "default_enabled": true,
    "mandatory": true
  }
}
```

Use this when building client UIs:

* **`supported_efforts`**: Filter effort selectors to these values, returned in descending effort order (highest first). When `null`, all gateway effort values are accepted. When omitted, the model does not expose effort selection.
* **`default_effort`**: Pre-select this effort when enabling reasoning. Maps to `reasoning.effort` in chat requests. If the value is `"none"`, treat it as "reasoning off by default" rather than pre-selecting disable when the user explicitly turns reasoning on.
* **`default_enabled`**: Default on/off state when the user has not set `reasoning.enabled`.
* **`supports_max_tokens`**: When present and `true`, show a token budget control and send `reasoning.max_tokens` instead of (or alongside) `reasoning.effort`. Omitted when the model does not support token-budget reasoning.
* **`persistent`**: When `true`, the model supports Codex's Persistent mode for long-running tasks. OpenRouter omits this field for other models. Don't send `persistent` as a `reasoning.effort` value.
* **`mandatory`**: When `true`, hide disable controls and do not send `effort: "none"` — the model rejects it.

Non-reasoning models and dynamic router models (`openrouter/auto`, `openrouter/free`) omit the `reasoning` field.

### Max Tokens for Reasoning

> [!NOTE]
>
> **Supported models**
>
> Currently supported by:
>
> <ul>
>   <li>Gemini thinking models</li>
>
>   <li>
>     Anthropic reasoning models (by using the `reasoning.max_tokens`  parameter)
>   </li>
>
>   <li>Some Alibaba Qwen thinking models (mapped to `thinking_budget`)</li>
> </ul>
>
> For Alibaba, support varies by model — please check the individual model descriptions to confirm whether `reasoning.max_tokens` (via `thinking_budget`) is available.

For models that support reasoning token allocation, you can control it like this:

* `"max_tokens": 2000` - Directly specifies the maximum number of tokens to use for reasoning

For models that only support `reasoning.effort` (see below), the `reasoning.max_tokens` value will be used to determine the effort level.

### Reasoning Effort Level

> [!NOTE]
>
> **Supported models**
>
> Currently supported by OpenAI reasoning models (o1 series, o3 series, GPT-5 series) and Grok models

The percentages below are of the request's output token limit (`max_output_tokens`, or `max_tokens` on Chat Completions):

* `"effort": "max"` - Allocates the largest portion of tokens for reasoning (approximately 95% of the limit)
* `"effort": "xhigh"` - Same allocation as max (approximately 95% of the limit)
* `"effort": "high"` - Allocates a large portion of tokens for reasoning (approximately 80% of the limit)
* `"effort": "medium"` - Allocates a moderate portion of tokens (approximately 50% of the limit)
* `"effort": "low"` - Allocates a smaller portion of tokens (approximately 20% of the limit)
* `"effort": "minimal"` - Allocates an even smaller portion of tokens (approximately 10% of the limit)
* `"effort": "none"` - Disables reasoning entirely

For models that only support `reasoning.max_tokens`, the effort level will be set based on the percentages above.

### Excluding Reasoning Tokens (Chat Completions only)

If you want the model to use reasoning internally but not include it in the response:

* `"exclude": true` - The model will still use reasoning, but it won't be returned in the response. The tokens are still billed and [count against `max_tokens`](#reasoning-tokens-and-max_tokens).

`exclude` is only honored on Chat Completions (`/api/v1/chat/completions`). The Responses API ignores it and always returns `reasoning` items in `output`; filter them out client-side if you do not want them.

### Enable Reasoning with Default Config

To enable reasoning with the default parameters:

* `"enabled": true` - Enables reasoning at the "medium" effort level with no exclusions.

### Examples

[Reasoning Tokens Examples](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-examples.md) has complete programs in TypeScript, Python, Go, and cURL:

* [Basic Usage with Reasoning Tokens](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-examples.md#basic-usage-with-reasoning-tokens)
* [Using Max Tokens for Reasoning](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-examples.md#using-max-tokens-for-reasoning)
* [Excluding Reasoning Tokens from Response (Chat Completions)](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-examples.md#excluding-reasoning-tokens-from-response-chat-completions)
* [Advanced Usage: Reasoning Chain-of-Thought](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-examples.md#advanced-usage-reasoning-chain-of-thought)

## Preserving Reasoning

### Responses API

To preserve reasoning across turns, send the previous response's `output` items back in the next request's `input`, in the order they were returned, and append your `function_call_output` items after them. Keep each `reasoning` item's `content`, `summary`, `signature`, and `encrypted_content` unchanged:

```json lines theme={null}
{
  "model": "anthropic/claude-sonnet-4.5",
  "reasoning": { "max_tokens": 2000 },
  "tools": [{ "type": "function", "name": "get_weather", "parameters": { "type": "object", "properties": { "city": { "type": "string" } }, "required": ["city"] } }],
  "input": [
    { "role": "user", "content": "What's the weather in Boston?" },
    { "type": "reasoning", "id": "rs_abc123", "summary": [], "content": [{ "type": "reasoning_text", "text": "The user wants the current weather, so I should call get_weather." }], "signature": "..." },
    { "type": "function_call", "id": "fc_abc123", "call_id": "call_abc123", "name": "get_weather", "arguments": "{\"city\":\"Boston\"}" },
    { "type": "function_call_output", "call_id": "call_abc123", "output": "{\"temperature_f\":62,\"conditions\":\"cloudy\"}" }
  ]
}
```

With OpenAI GPT-5.6 and newer you can also control which turns' reasoning the model sees; see [Reasoning Context Mode](#reasoning-context-mode).

### Chat Completions

To preserve reasoning context across multiple turns, you can pass it back to the API in one of two ways:

1. **`message.reasoning`** (string): Pass the plaintext reasoning as a string field on the assistant message
2. **`message.reasoning_details`** (array): Pass the full reasoning\_details block

Use `reasoning_details` when working with models that return special reasoning types (such as encrypted or summarized) - this preserves the full structure needed for those models.

For models that only return raw reasoning strings, you can use the simpler `reasoning` field. You can also use `reasoning_content` as an alias - it functions identically to `reasoning`.

The `reasoning_details` functionality works identically across all supported reasoning models. You can easily switch between OpenAI reasoning models (like `~openai/gpt-sol-latest`) and Anthropic reasoning models (like `~anthropic/claude-sonnet-latest`) without changing your code structure.

Preserving reasoning blocks is useful specifically for tool calling. When models like Claude invoke tools, it is pausing its construction of a response to await external information. When tool results are returned, the model will continue building that existing response. This necessitates preserving reasoning blocks during tool use, for a couple of reasons:

**Reasoning continuity**: The reasoning blocks capture the model's step-by-step reasoning that led to tool requests. When you post tool results, including the original reasoning ensures the model can continue its reasoning from where it left off.

**Context maintenance**: While tool results appear as user messages in the API structure, they're part of a continuous reasoning flow. Preserving reasoning blocks maintains this conceptual flow across multiple API calls.

> [!NOTE]
>
> **Important for Reasoning Models**
>
> When providing reasoning\_details blocks, the entire sequence of consecutive reasoning blocks must match the outputs generated by the model during the original request; you cannot rearrange or modify the sequence of these blocks.

### Example: Preserving Reasoning Blocks with OpenRouter and Claude

The Python and TypeScript tabs use the agent helper `call_model` / `callModel`, which runs the tool loop for you and replays the assistant turn with its reasoning blocks, so you never handle `message.reasoning_details` yourself. To see the replay written out against Chat Completions, use the Go or cURL tab.

```python Python expandable lines theme={null}
import asyncio
import os

from pydantic import BaseModel
from openrouter_agent import OpenRouter, call_model, tool


class WeatherInput(BaseModel):
    location: str


class WeatherOutput(BaseModel):
    location: str
    temperature: int
    condition: str
    humidity: int


# Define tools once and reuse
get_weather = tool(
    name="get_weather",
    description="Get current weather",
    input_schema=WeatherInput,
    output_schema=WeatherOutput,
    execute=lambda params, ctx: WeatherOutput(
        location=params.location,
        temperature=45,
        condition="rainy",
        humidity=85,
    ),
)


async def main() -> None:
    client = OpenRouter(api_key=os.environ["OPENROUTER_API_KEY"])

    # The agent loop runs the tool call and sends the assistant turn back with its
    # reasoning blocks preserved unmodified, so Claude continues reasoning from
    # where it left off.
    # Note: You can use '~openai/gpt-sol-latest' instead of '~anthropic/claude-sonnet-latest' - they're completely interchangeable
    result = call_model(
        client,
        {
            "model": "~anthropic/claude-sonnet-latest",
            "input": "What's the weather like in Boston? Then recommend what to wear.",
            "tools": [get_weather],
            "reasoning": {"max_tokens": 2000},
        },
    )

    print(await result.get_text())


asyncio.run(main())

```

```typescript TypeScript expandable lines theme={null}
import { OpenRouter } from '@openrouter/sdk';
import { callModel, tool } from '@openrouter/agent';
import { z } from 'zod';

const client = new OpenRouter({ apiKey: process.env.OPENROUTER_API_KEY });

// Define tools once and reuse
const getWeather = tool({
  name: 'get_weather',
  description: 'Get current weather',
  inputSchema: z.object({ location: z.string() }),
  execute: async ({ location }) => ({
    location,
    temperature: 45,
    condition: 'rainy',
    humidity: 85,
  }),
});

// The agent loop runs the tool call and sends the assistant turn back with its
// reasoning blocks preserved unmodified, so Claude continues reasoning from
// where it left off.
// Note: You can use '~openai/gpt-sol-latest' instead of '~anthropic/claude-sonnet-latest' - they're completely interchangeable
const result = callModel(client, {
  model: '~anthropic/claude-sonnet-latest',
  input: "What's the weather like in Boston? Then recommend what to wear.",
  tools: [getWeather] as const,
  reasoning: { maxTokens: 2000 },
});

const text = await result.getText();
console.log(text);

```

```go title="Go" lines theme={null}
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
)

type obj = map[string]any

func chat(body obj) obj {
	b, _ := json.Marshal(body)
	req, _ := http.NewRequest("POST", "https://openrouter.ai/api/v1/chat/completions", bytes.NewReader(b))
	req.Header.Set("Authorization", "Bearer "+os.Getenv("OPENROUTER_API_KEY"))
	req.Header.Set("Content-Type", "application/json")
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		log.Fatal(err)
	}
	defer resp.Body.Close()
	raw, _ := io.ReadAll(resp.Body)
	if resp.StatusCode != http.StatusOK {
		log.Fatalf("HTTP %d: %s", resp.StatusCode, raw)
	}
	var r struct{ Choices []struct{ Message obj } }
	if err := json.Unmarshal(raw, &r); err != nil || len(r.Choices) == 0 {
		log.Fatalf("bad response: %s", raw)
	}
	return r.Choices[0].Message
}

func main() {
	// Define tools once and reuse
	tools := []any{obj{"type": "function", "function": obj{
		"name":        "get_weather",
		"description": "Get current weather",
		"parameters": obj{
			"type":       "object",
			"properties": obj{"location": obj{"type": "string"}},
			"required":   []string{"location"},
		},
	}}}
	messages := []any{obj{"role": "user", "content": "What's the weather like in Boston? Then recommend what to wear."}}

	// The loop runs the tool call and sends the assistant turn back with its
	// reasoning_details preserved unmodified, so Claude continues reasoning from
	// where it left off.
	// Note: You can use '~openai/gpt-sol-latest' instead of '~anthropic/claude-sonnet-latest' - they're completely interchangeable
	for {
		msg := chat(obj{
			"model":     "~anthropic/claude-sonnet-latest",
			"messages":  messages,
			"tools":     tools,
			"reasoning": obj{"max_tokens": 2000},
		})
		messages = append(messages, msg) // includes reasoning_details as-is
		calls, _ := msg["tool_calls"].([]any)
		if len(calls) == 0 {
			fmt.Println(msg["content"])
			return
		}
		for _, c := range calls {
			call := c.(obj)
			fn := call["function"].(obj)
			var args struct{ Location string }
			json.Unmarshal([]byte(fmt.Sprint(fn["arguments"])), &args)
			out, _ := json.Marshal(obj{"location": args.Location, "temperature": 45, "condition": "rainy", "humidity": 85})
			messages = append(messages, obj{"role": "tool", "tool_call_id": call["id"], "content": string(out)})
		}
	}
}

```

```bash title="cURL" lines theme={null}
# Tool definition, sent with every request
TOOLS='[{"type":"function","function":{"name":"get_weather","description":"Get current weather","parameters":{"type":"object","properties":{"location":{"type":"string"}},"required":["location"]}}}]'

# Note: You can use '~openai/gpt-sol-latest' instead of '~anthropic/claude-sonnet-latest' - they're completely interchangeable
chat() {
  jq -n --argjson msgs "$1" --argjson tools "$TOOLS" \
    '{model: "~anthropic/claude-sonnet-latest", messages: $msgs, tools: $tools, reasoning: {max_tokens: 2000}}' |
    curl -sS https://openrouter.ai/api/v1/chat/completions \
      -H "Authorization: Bearer $OPENROUTER_API_KEY" \
      -H "Content-Type: application/json" \
      -d @-
}

MESSAGES=$(jq -n --arg q "What's the weather like in Boston? Then recommend what to wear." '[{role: "user", content: $q}]')

# Loop until Claude answers without requesting another tool call
while :; do
  ASSISTANT=$(chat "$MESSAGES" | jq '.choices[0].message')

  if [ "$(jq '(.tool_calls // []) | length' <<<"$ASSISTANT")" -eq 0 ]; then
    jq -r '.content' <<<"$ASSISTANT"
    break
  fi

  # Send the assistant turn back unmodified (including reasoning_details) plus the tool results,
  # so Claude continues reasoning from where it left off.
  MESSAGES=$(jq -n --argjson m "$MESSAGES" --argjson a "$ASSISTANT" '$m + [$a] + [$a.tool_calls[] | {
    role: "tool",
    tool_call_id: .id,
    content: ({location: (.function.arguments | fromjson).location, temperature: 45, condition: "rainy", humidity: 85} | tojson)
  }]')
done

```

```text title="Output" theme={null}
**Boston right now:** 45°, rainy, 85% humidity. I'm assuming the temperature is in °F, since the tool didn't give a unit.

**What to wear:**
- **Outer layer:** A waterproof rain jacket, or a water-resistant coat with a hood. An umbrella helps too, but a hood is better if it's windy.
- **Warmth:** A warm mid-layer such as a sweater, fleece, or light hoodie. The damp air will make 45° feel colder.
- **Bottoms:** Long pants that dry quickly. Jeans will stay wet and cold if they soak through.
- **Shoes:** Waterproof boots or shoes, with wool or moisture-wicking socks.
- **Extras:** A light hat or beanie if you're out for long. Gloves are optional.

...
```

For more detailed information about thinking encryption, redacted blocks, and advanced use cases, see [Anthropic's documentation on extended thinking](https://docs.anthropic.com/en/docs/build-with-claude/tool-use#extended-thinking).

For more information about OpenAI reasoning models, see [OpenAI's reasoning documentation](https://platform.openai.com/docs/guides/reasoning#keeping-reasoning-items-in-context).

## Reasoning Context Mode

When you echo reasoning items back in your conversation history, you can control which reasoning the model has access to with the `reasoning.context` parameter:

* **`auto`**: The model uses its default context mode. Omitting `reasoning.context` has the same effect.
* **`all_turns`**: The model can reference reasoning from all turns present in the input. Use this for multi-turn conversations where you want the model to build on its previous chain of thought.
* **`current_turn`**: The model only uses reasoning from the current turn. Prior reasoning items in the input are ignored. Use this when you want a fresh reasoning pass without influence from earlier turns.

> [!NOTE]
>
> `reasoning.context` is only supported by OpenAI GPT-5.6 and newer.

When using the Responses API with manual state management (echoing output items back as input), set `reasoning.context`. OpenRouter automatically requests encrypted reasoning content from reasoning-capable providers, so replay the returned `encrypted_content` unchanged; no explicit `include` field is required:

```json theme={null}
{
  "model": "~openai/gpt-sol-latest",
  "input": [
    { "role": "user", "content": "Solve this math problem step by step: ..." },
    {
      "type": "reasoning",
      "id": "rs_abc123",
      "encrypted_content": "...",
      "summary": [{ "type": "summary_text", "text": "Analyzed the equation..." }]
    },
    {
      "type": "message",
      "role": "assistant",
      "content": [{ "type": "output_text", "text": "The answer is 42." }]
    },
    { "role": "user", "content": "Now explain it differently." }
  ],
  "reasoning": {
    "effort": "high",
    "context": "all_turns"
  }
}
```

> [!NOTE]
>
> The default value of `context` may vary by model. Set it explicitly if your use case requires a specific behavior.

## Reasoning Mode

For models that offer a pro reasoning variant, the `reasoning.mode` parameter controls which variant serves your request:

* **`standard`**: The model's standard reasoning behavior. Omitting `reasoning.mode` has the same effect.
* **`pro`**: Routes the request to the model's pro variant, which uses deeper multi-pass reasoning for harder problems.

> [!NOTE]
>
> `reasoning.mode` is only supported by OpenAI GPT-5.6 and newer, when served by OpenAI or Azure. Amazon Bedrock's OpenAI-compatible API accepts the field but silently ignores it, so pro reasoning is not available on Bedrock — OpenRouter only routes pro requests to providers that honor mode selection.

For each supported model, there are two equivalent ways to request pro mode on OpenRouter:

1. Send `reasoning.mode: "pro"` with the standard model — OpenRouter reroutes the request to the matching `*-pro` model.
2. Call the `*-pro` model listing directly.

```json theme={null}
{
  "model": "~openai/gpt-sol-latest",
  "input": "Prove that there are infinitely many primes.",
  "reasoning": {
    "mode": "pro"
  }
}
```

> [!NOTE]
>
> * `mode` is independent of `effort`: you can combine `mode: "pro"` with any supported request-level effort. It cannot be combined with a [mid-conversation effort update](#mid-conversation-effort), which OpenAI does not accept on pro models, so that combination is rejected with a 400.
> * Pro mode bills at the same per-token rates as standard mode, but typically consumes more tokens.

## Reasoning with the Anthropic Messages API

Requests sent through the [Anthropic Messages API](https://openrouter.ai/docs/api/api-reference/anthropic-messages/create-a-message.md) control reasoning with Anthropic's native `thinking` and `output_config.effort` fields. OpenRouter normalizes both into the unified `reasoning` parameter, so they work on every reasoning model, not only Claude.

| Messages API request | Unified `reasoning` equivalent |
| - | - |
| `output_config: { effort }` | `reasoning: { effort }` |
| `thinking: { type: "enabled", budget_tokens }` | `reasoning: { max_tokens: budget_tokens }` |
| `thinking: { type: "adaptive" }` | `reasoning: { enabled: true }` |
| `thinking: { type: "disabled" }` | `reasoning: { enabled: false }` |

`output_config.effort` takes precedence over `thinking.type: "adaptive"`. Sending `thinking: { type: "adaptive" }` together with `output_config: { effort: "high" }` means high effort on every model. Claude receives both fields unchanged, while a model such as GPT-5 or MiniMax receives `reasoning_effort: "high"` in its own vocabulary, translated the same way as request-level `reasoning.effort`.

When `thinking: { type: "enabled", budget_tokens }` and `output_config.effort` are sent together, Claude receives both unchanged. The unified `reasoning` parameter accepts either `effort` or `max_tokens` but not both, so every other model receives `reasoning.effort` and the budget is not forwarded. Send only `thinking.budget_tokens` to control other models by token budget.

`thinking: { type: "adaptive" }` without an `output_config.effort` leaves the effort to the model. Claude runs its native adaptive thinking, and other models use their default reasoning effort, which the models endpoint reports as [`reasoning.default_effort`](#discovering-per-model-reasoning-options).

`thinking: { type: "disabled" }` disables reasoning even when an `output_config.effort` is also present. Claude still receives the `output_config.effort`, since Anthropic applies it to the whole response, and other models receive no reasoning effort.

> [!NOTE]
>
> OpenAI models expose two knobs, `reasoning.effort` and `text.verbosity`, and the Messages API request shape has one. `output_config.effort` maps to `reasoning.effort` only, and it is not sent as `text.verbosity`. Anthropic's `xhigh` and `max` levels stay reasoning efforts and are translated to the model's [supported reasoning efforts](#discovering-per-model-reasoning-options). To set OpenAI response verbosity, use the [`verbosity`](https://openrouter.ai/docs/api_reference/parameters#verbosity) parameter on the Chat Completions or Responses API.

## Changing Effort Mid-Conversation

Request-level effort applies to the whole conversation, so raising it for one hard turn and lowering it again on the next changes the request prefix and invalidates the prompt cache. Some models instead accept an effort change as an item in the conversation history. The change applies from that point onward and stays in effect until the next change, the preceding items are untouched, and the cache stays warm. Keep the item at the same position in every later request.

All three OpenRouter APIs expose this, each in the shape native to that API. The Chat Completions form is an OpenRouter extension, since OpenAI's own Chat Completions API has no per-message equivalent.

```json lines theme={null}
// Responses API
{
  "model": "anthropic/claude-fable-5.2",
  "reasoning": { "effort": "high" },
  "input": [
    { "role": "user", "content": "Plan the migration." },
    { "type": "message", "role": "assistant", "content": [{ "type": "output_text", "text": "Here's the plan: ..." }] },
    { "type": "configuration_update", "reasoning": { "effort": "low" } },
    { "role": "user", "content": "Now rename the config file." }
  ]
}
```

```json lines theme={null}
// Chat Completions
{
  "model": "anthropic/claude-fable-5.2",
  "reasoning": { "effort": "high" },
  "messages": [
    { "role": "user", "content": "Plan the migration." },
    { "role": "assistant", "content": "Here's the plan: ..." },
    { "role": "system", "content": "", "configuration_update": { "reasoning": { "effort": "low" } } },
    { "role": "user", "content": "Now rename the config file." }
  ]
}
```

```json lines theme={null}
// Anthropic Messages API
{
  "model": "anthropic/claude-fable-5.2",
  "max_tokens": 4096,
  "output_config": { "effort": "high" },
  "messages": [
    { "role": "user", "content": "Plan the migration." },
    { "role": "assistant", "content": "Here's the plan: ..." },
    { "role": "system", "content": [], "output_config": { "effort": "low" } },
    { "role": "user", "content": "Now rename the config file." }
  ]
}
```

The three forms are interchangeable: OpenRouter normalizes each into one internal representation and re-emits it in the form the selected provider accepts. A Responses `configuration_update` sent to a Claude model becomes a per-message `output_config`, and a Chat Completions or Messages API update sent to an OpenAI model becomes a Responses `configuration_update` item. The request-level effort (`reasoning.effort` or `output_config.effort`) is independent of the per-item updates and still sets the baseline for turns before the first update.

Effort values are translated to the target model's vocabulary the same way as request-level effort. Claude accepts `low`, `medium`, `high`, `xhigh`, and `max` (`minimal` is sent as `low`, `none` is rejected). OpenAI models accept the efforts listed in their [supported reasoning efforts](#discovering-per-model-reasoning-options), and an update with an effort the model does not support is rejected with a 400.

> [!NOTE]
>
> * Put the update directly before the user turn it should apply to, on a content-less system message (Chat Completions and Messages API) or a `configuration_update` item (Responses API). An update ahead of the first user turn is allowed; on Claude models it stays inline in `messages` while ordinary system text is still sent as the top-level `system` prompt, so a system message that carries both text and an update is split in two.
> * Do not place two updates next to each other. The first would apply to nothing; OpenAI rejects adjacent `configuration_update` items, and OpenRouter applies the same rule on every API so the three forms stay interchangeable.
> * An update after the last user turn is accepted and applies to the response generated by that request. Keep it in the same position in later requests so the cached prefix still matches.
> * Updates cannot be combined with `truncation: "auto"` in the Responses API, and on any API they cannot be combined with `reasoning.mode: "pro"` or sent to a pro model variant such as `openai/gpt-6-astra-pro`.
> * Mid-conversation effort updates are not accepted on the [Batch API](https://openrouter.ai/docs/batch-quickstart.md) and are rejected per line.

> [!NOTE]
>
> Support is per model and OpenRouter enables it as providers roll it out. Models that accept mid-conversation effort changes include Claude Fable 5.2, Claude Fable 5.1, Claude Opus 5, and the standard OpenAI GPT-6 models (Astra, Sol, Luna) and GPT-6.1 models (Sol, Terra; see the [GPT-6 migration guide](https://openrouter.ai/docs/cookbook/evaluate-and-optimize/model-migrations/gpt-6.md#mid-conversation-effort-with-configuration_update) for the pro-mode exclusion). Requests that use an update are routed only to endpoints that accept it, and a request for a model that does not support it is rejected with a 400 instead of being sent with the update silently dropped.

## Reasoning Details API Shape

This section documents the Chat Completions (`/api/v1/chat/completions`) response shape. On the Responses API, reasoning arrives as `reasoning` items in `output` instead; see [Basic Usage with Reasoning Tokens](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-examples.md#basic-usage-with-reasoning-tokens).

When reasoning models generate responses, the reasoning information is structured in a standardized format through the `reasoning_details` array. This section documents the API response structure for reasoning details in both streaming and non-streaming responses.

### reasoning\_details Array Structure

The `reasoning_details` field contains an array of reasoning detail objects. Each object in the array represents a specific piece of reasoning information and follows one of three possible types. The location of this array differs between streaming and non-streaming responses.

* **Non-streaming responses**: `reasoning_details` appears in `choices[].message.reasoning_details`
* **Streaming responses**: `reasoning_details` appears in `choices[].delta.reasoning_details` for each chunk

#### Common Fields

All reasoning detail objects share these common fields:

* `id` (string | null): Unique identifier for the reasoning detail
* `index` (number, optional): Sequential index of the reasoning detail

#### Reasoning Detail Types

**1. Summary Type (`reasoning.summary`)**

Contains a high-level summary of the reasoning process:

```json lines theme={null}
{
  "type": "reasoning.summary",
  "summary": "The model analyzed the problem by first identifying key constraints, then evaluating possible solutions...",
  "id": "reasoning-summary-1",
  "index": 0
}
```

**2. Encrypted Type (`reasoning.encrypted`)**

Contains encrypted reasoning data that may be redacted or protected:

```json lines theme={null}
{
  "type": "reasoning.encrypted",
  "data": "eyJlbmNyeXB0ZWQiOiJ0cnVlIiwiY29udGVudCI6IltSRURBQ1RFRF0ifQ==",
  "id": "reasoning-encrypted-1",
  "index": 1
}
```

**3. Text Type (`reasoning.text`)**

Contains raw text reasoning with optional signature verification:

```json lines theme={null}
{
  "type": "reasoning.text",
  "text": "Let me think through this step by step:\n1. First, I need to understand the user's question...",
  "signature": "sha256:abc123def456...",
  "id": "reasoning-text-1",
  "index": 2
}
```

### Response Examples

#### Non-Streaming Response

In non-streaming responses, `reasoning_details` appears in the message:

```json expandable lines theme={null}
{
  "choices": [
    {
      "message": {
        "role": "assistant",
        "content": "Based on my analysis, I recommend the following approach...",
        "reasoning_details": [
          {
            "type": "reasoning.summary",
            "summary": "Analyzed the problem by breaking it into components",
            "id": "reasoning-summary-1",
            "index": 0
          },
          {
            "type": "reasoning.text",
            "text": "Let me work through this systematically:\n1. First consideration...\n2. Second consideration...",
            "signature": null,
            "id": "reasoning-text-1",
            "index": 1
          }
        ]
      }
    }
  ]
}
```

#### Streaming Response

In streaming responses, `reasoning_details` appears in delta chunks as the reasoning is generated:

```json lines theme={null}
{
  "choices": [
    {
      "delta": {
        "reasoning_details": [
          {
            "type": "reasoning.text",
            "text": "Let me think about this step by step...",
            "signature": null,
            "id": "reasoning-text-1",
            "index": 0
          }
        ]
      }
    }
  ]
}
```

**Streaming Behavior Notes:**

* Each reasoning detail chunk is sent as it becomes available
* The `reasoning_details` array in each chunk may contain one or more reasoning objects
* For encrypted reasoning, the content may appear as `[REDACTED]` in streaming responses
* The complete reasoning sequence is built by concatenating all chunks in order

## Legacy Parameters

For backward compatibility, Chat Completions (`/api/v1/chat/completions`) still accepts the following legacy parameters. The Responses API does not accept them:

* `include_reasoning: true` - Equivalent to `reasoning: {}`
* `include_reasoning: false` - Equivalent to `reasoning: { exclude: true }`

However, we recommend using the new unified `reasoning` parameter for better control and future compatibility.

## Provider-Specific Reasoning Implementation

[Provider-Specific Reasoning](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-providers.md) covers provider mappings for reasoning settings:

* [Anthropic Models with Reasoning Tokens](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-providers.md#anthropic-models-with-reasoning-tokens)
* [Reasoning Max Tokens for Anthropic Models](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-providers.md#reasoning-max-tokens-for-anthropic-models)
* [Summarized Thinking](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-providers.md#summarized-thinking)
* [Example: Streaming with Anthropic Reasoning Tokens](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-providers.md#example-streaming-with-anthropic-reasoning-tokens)
* [Google Gemini 3 Models with Thinking Levels](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-providers.md#google-gemini-3-models-with-thinking-levels)
* [Using max\_tokens with Gemini 3](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-providers.md#using-max_tokens-with-gemini-3)
* [Example: Using Thinking Levels with Gemini 3](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens-providers.md#example-using-thinking-levels-with-gemini-3)

</fetched-web-content>
````

**Tool result:**

```
REDIRECT DETECTED: The URL redirects to a location that was not fetched automatically.

    Original URL: https://ai.google.dev/api/generate-content
    Redirect URL (from the server's Location header — server-supplied, not verified): https://aistudio.google.com/api-reference/generate-content
    Status: 301 Moved Permanently
```

**Tool result:**

````
Fetched https://openrouter.ai/docs/features/tool-calling from a non-preapproved source (HTTP 200 OK, text/markdown, 44503 characters).
<fetched-web-content>
---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://openrouter.ai/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://openrouter.ai/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Client Tools

> Use client tools in your prompts

Tool calls (also known as function calls) give an LLM access to external tools. The LLM does not call the tools directly. Instead, it suggests the tool to call. The user then calls the tool separately and provides the results back to the LLM. Finally, the LLM formats the response into an answer to the user's original question.

OpenRouter standardizes the tool calling interface across models and providers, making it easy to integrate external tools with any supported model.

**Supported Models**: You can find models that support tool calling by filtering on [openrouter.ai/models?supported\_parameters=tools](https://openrouter.ai/models?supported_parameters=tools).

If you prefer to learn from a full end-to-end example, keep reading.

## Tool calling with the Agent SDK

The OpenRouter Agent SDK (`@openrouter/agent` for TypeScript, `openrouter_agent` for Python) runs the tool-calling loop for you. You define a tool with a name, description, input schema, and an `execute` function. When the model requests the tool, the SDK validates the arguments, runs your function, sends the result back to the model, and repeats until the model gives a final answer.

You don't need to append output items, match tool call IDs, or write your own agentic loop. The example below uses the same Project Gutenberg book search tool as the rest of this page.

```typescript title="TypeScript" lines theme={null}
import { OpenRouter } from '@openrouter/sdk';
import { callModel, tool } from '@openrouter/agent';
import { z } from 'zod';

const openRouter = new OpenRouter({ apiKey: process.env.OPENROUTER_API_KEY });

const searchGutenbergBooks = tool({
  name: 'searchGutenbergBooks',
  description:
    'Search for books in the Project Gutenberg library based on specified search terms',
  inputSchema: z.object({
    search_terms: z
      .array(z.string())
      .describe("List of search terms to find books in the Gutenberg library (e.g. ['dickens', 'great'] to search for books by Dickens with 'great' in the title)"),
  }),
  execute: async ({ search_terms }) => {
    const query = encodeURIComponent(search_terms.join(' '));
    const response = await fetch(`https://gutendex.com/books?search=${query}`);
    const data = (await response.json()) as {
      results: { id: number; title: string; authors: { name: string }[] }[];
    };
    return data.results.map((book) => ({
      id: book.id,
      title: book.title,
      authors: book.authors.map((author) => ({ name: author.name })),
    }));
  },
});

const result = callModel(openRouter, {
  model: 'google/gemini-3-flash-preview',
  instructions: 'You are a helpful assistant.',
  input: 'What are the titles of some James Joyce books?',
  tools: [searchGutenbergBooks] as const,
});

// The SDK runs the tool and sends the results back to the model
console.log(await result.getText());

```

```python title="Python" lines theme={null}
import asyncio
import os

import httpx
from pydantic import BaseModel, Field
from openrouter_agent import OpenRouter, call_model, tool


class SearchInput(BaseModel):
    search_terms: list[str] = Field(
        description="List of search terms to find books in the Gutenberg library (e.g. ['dickens', 'great'] to search for books by Dickens with 'great' in the title)"
    )


class Author(BaseModel):
    name: str


class Book(BaseModel):
    id: int
    title: str
    authors: list[Author]


class SearchOutput(BaseModel):
    books: list[Book]


def search_gutenberg_books(params: SearchInput, ctx) -> SearchOutput:
    response = httpx.get(
        "https://gutendex.com/books",
        params={"search": " ".join(params.search_terms)},
        timeout=30,
    )
    data = response.json()
    return SearchOutput(
        books=[
            Book(
                id=book["id"],
                title=book["title"],
                authors=[Author(name=a["name"]) for a in book["authors"]],
            )
            for book in data["results"]
        ]
    )


async def main() -> None:
    client = OpenRouter(api_key=os.environ["OPENROUTER_API_KEY"])

    search_tool = tool(
        name="searchGutenbergBooks",
        description="Search for books in the Project Gutenberg library based on specified search terms",
        input_schema=SearchInput,
        output_schema=SearchOutput,
        execute=search_gutenberg_books,
    )

    result = call_model(
        client,
        {
            "model": "google/gemini-3-flash-preview",
            "instructions": "You are a helpful assistant.",
            "input": "What are the titles of some James Joyce books?",
            "tools": [search_tool],
        },
    )

    # The SDK runs the tool and sends the results back to the model
    print(await result.get_text())


asyncio.run(main())

```

```go title="Go" lines theme={null}
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"net/url"
	"os"
	"strings"
)

func searchGutenbergBooks(searchTerms []string) any {
	resp, err := http.Get("https://gutendex.com/books?search=" + url.QueryEscape(strings.Join(searchTerms, " ")))
	if err != nil {
		return map[string]string{"error": err.Error()}
	}
	defer resp.Body.Close()
	var data struct {
		Results []struct {
			ID      int    `json:"id"`
			Title   string `json:"title"`
			Authors []struct {
				Name string `json:"name"`
			} `json:"authors"`
		} `json:"results"`
	}
	json.NewDecoder(resp.Body).Decode(&data)
	return data.Results
}

func main() {
	tools := []any{map[string]any{
		"type": "function",
		"function": map[string]any{
			"name":        "searchGutenbergBooks",
			"description": "Search for books in the Project Gutenberg library based on specified search terms",
			"parameters": map[string]any{
				"type": "object",
				"properties": map[string]any{
					"search_terms": map[string]any{
						"type":        "array",
						"items":       map[string]any{"type": "string"},
						"description": "List of search terms to find books in the Gutenberg library (e.g. ['dickens', 'great'] to search for books by Dickens with 'great' in the title)",
					},
				},
				"required": []string{"search_terms"},
			},
		},
	}}

	messages := []any{
		map[string]any{"role": "system", "content": "You are a helpful assistant."},
		map[string]any{"role": "user", "content": "What are the titles of some James Joyce books?"},
	}

	// Agentic loop: send tools, run requested tool calls, send results back
	for {
		body, _ := json.Marshal(map[string]any{
			"model":    "google/gemini-3-flash-preview",
			"messages": messages,
			"tools":    tools,
		})
		req, _ := http.NewRequest("POST", "https://openrouter.ai/api/v1/chat/completions", bytes.NewReader(body))
		req.Header.Set("Authorization", "Bearer "+os.Getenv("OPENROUTER_API_KEY"))
		req.Header.Set("Content-Type", "application/json")
		resp, err := http.DefaultClient.Do(req)
		if err != nil {
			log.Fatal(err)
		}
		raw, _ := io.ReadAll(resp.Body)
		resp.Body.Close()

		var out struct {
			Choices []struct {
				Message map[string]any `json:"message"`
			} `json:"choices"`
		}
		if err := json.Unmarshal(raw, &out); err != nil || len(out.Choices) == 0 {
			log.Fatalf("unexpected response (%d): %s", resp.StatusCode, raw)
		}
		msg := out.Choices[0].Message
		messages = append(messages, msg)

		calls, _ := msg["tool_calls"].([]any)
		if len(calls) == 0 {
			fmt.Println(msg["content"])
			return
		}
		for _, c := range calls {
			call := c.(map[string]any)
			fn := call["function"].(map[string]any)
			var args struct {
				SearchTerms []string `json:"search_terms"`
			}
			argStr, _ := fn["arguments"].(string)
			json.Unmarshal([]byte(argStr), &args)
			result, _ := json.Marshal(searchGutenbergBooks(args.SearchTerms))
			messages = append(messages, map[string]any{
				"role":         "tool",
				"tool_call_id": call["id"],
				"content":      string(result),
			})
		}
	}
}

```

```text title="Output" theme={null}
Some of the most famous books and works by **James Joyce** include:

*   ***Ulysses*** (1922) – His most famous work, known for its stream-of-consciousness technique.
*   ***A Portrait of the Artist as a Young Man*** (1916) – A semi-autobiographical novel featuring his recurring character Stephen Dedalus.
*   ***Dubliners*** (1914) – A collection of 15 short stories depicting life in Dublin at the turn of the century (includes the famous story "The Dead").
*   ***Finnegans Wake*** (1939) – His final, highly experimental, and complex work.
*   ***Chamber Music*** (1907) – A collection of poetry.
*   ***Exiles*** (1918) – Joyce's only published play.
*   ***Pomes Penyeach*** (1927) – Another collection of his poetry.
*   ***Stephen Hero*** (Published posthumously in 1944) – An early draft and precursor to *A Portrait of the Artist as a Young Man*.
```

## How tool calling works under the hood

The rest of this page does by hand what the Agent SDK does for you: it sends the tools, runs the requested calls, returns the results to the model, and loops until the model gives a final answer.

### Request Body Examples

Tool calling with OpenRouter involves three key steps. Here are the essential request body formats for each step, first for the [Responses API](https://openrouter.ai/docs/api_reference/responses/overview.md) (`POST /api/v1/responses`) and then for Chat Completions (`POST /api/v1/chat/completions`).

#### Responses API

##### Step 1: Inference Request with Tools

```json expandable lines theme={null}
{
  "model": "google/gemini-3-flash-preview",
  "input": [
    {
      "role": "user",
      "content": "What are the titles of some James Joyce books?"
    }
  ],
  "tools": [
    {
      "type": "function",
      "name": "search_gutenberg_books",
      "description": "Search for books in the Project Gutenberg library",
      "parameters": {
        "type": "object",
        "properties": {
          "search_terms": {
            "type": "array",
            "items": {"type": "string"},
            "description": "List of search terms to find books"
          }
        },
        "required": ["search_terms"],
        "additionalProperties": false
      }
    }
  ]
}
```

##### Step 2: Tool Execution (Client-Side)

After receiving a response whose `output` contains a `function_call` item, execute the requested tool locally and prepare the result:

```javascript lines theme={null}
// Model responds with a function_call output item, you execute the tool locally
const toolResult = await searchGutenbergBooks(["James", "Joyce"]);
```

```python title="Python" lines theme={null}
# Model responds with a function_call output item, you execute the tool locally
tool_result = search_gutenberg_books(["James", "Joyce"])
```

```go title="Go" lines theme={null}
// Model responds with a function_call output item, you execute the tool locally
toolResult, err := searchGutenbergBooks([]string{"James", "Joyce"})
if err != nil {
	log.Fatal(err)
}
```

##### Step 3: Inference Request with Tool Results

```json expandable lines theme={null}
{
  "model": "google/gemini-3-flash-preview",
  "input": [
    {
      "role": "user",
      "content": "What are the titles of some James Joyce books?"
    },
    {
      "type": "function_call",
      "call_id": "call_abc123",
      "name": "search_gutenberg_books",
      "arguments": "{\"search_terms\": [\"James\", \"Joyce\"]}"
    },
    {
      "type": "function_call_output",
      "call_id": "call_abc123",
      "output": "[{\"id\": 4300, \"title\": \"Ulysses\", \"authors\": [{\"name\": \"Joyce, James\"}]}]"
    }
  ],
  "tools": [
    {
      "type": "function",
      "name": "search_gutenberg_books",
      "description": "Search for books in the Project Gutenberg library",
      "parameters": {
        "type": "object",
        "properties": {
          "search_terms": {
            "type": "array",
            "items": {"type": "string"},
            "description": "List of search terms to find books"
          }
        },
        "required": ["search_terms"],
        "additionalProperties": false
      }
    }
  ]
}
```

#### Chat Completions API

On Chat Completions, function tools are nested under `function`, the model returns `tool_calls` on an assistant message, and tool results go back as `role: "tool"` messages.

##### Step 1: Inference Request with Tools

```json expandable lines theme={null}
{
  "model": "google/gemini-3-flash-preview",
  "messages": [
    {
      "role": "user",
      "content": "What are the titles of some James Joyce books?"
    }
  ],
  "tools": [
    {
      "type": "function",
      "function": {
        "name": "search_gutenberg_books",
        "description": "Search for books in the Project Gutenberg library",
        "parameters": {
          "type": "object",
          "properties": {
            "search_terms": {
              "type": "array",
              "items": {"type": "string"},
              "description": "List of search terms to find books"
            }
          },
          "required": ["search_terms"]
        }
      }
    }
  ]
}
```

##### Step 2: Tool Execution (Client-Side)

After receiving the model's response with `tool_calls`, execute the requested tool locally and prepare the result:

```javascript lines theme={null}
// Model responds with tool_calls, you execute the tool locally
const toolResult = await searchGutenbergBooks(["James", "Joyce"]);
```

```bash title="cURL" lines theme={null}
# Model responds with tool_calls, you execute the tool locally
TOOL_RESULT=$(search_gutenberg_books "James" "Joyce")
```

##### Step 3: Inference Request with Tool Results

```json expandable lines theme={null}
{
  "model": "google/gemini-3-flash-preview",
  "messages": [
    {
      "role": "user",
      "content": "What are the titles of some James Joyce books?"
    },
    {
      "role": "assistant",
      "content": null,
      "tool_calls": [
        {
          "id": "call_abc123",
          "type": "function",
          "function": {
            "name": "search_gutenberg_books",
            "arguments": "{\"search_terms\": [\"James\", \"Joyce\"]}"
          }
        }
      ]
    },
    {
      "role": "tool",
      "tool_call_id": "call_abc123",
      "content": "[{\"id\": 4300, \"title\": \"Ulysses\", \"authors\": [{\"name\": \"Joyce, James\"}]}]"
    }
  ],
  "tools": [
    {
      "type": "function",
      "function": {
        "name": "search_gutenberg_books",
        "description": "Search for books in the Project Gutenberg library",
        "parameters": {
          "type": "object",
          "properties": {
            "search_terms": {
              "type": "array",
              "items": {"type": "string"},
              "description": "List of search terms to find books"
            }
          },
          "required": ["search_terms"]
        }
      }
    }
  ]
}
```

**Note**: On both APIs, the `tools` parameter must be included in every request (Steps 1 and 3) so the router can validate the tool schema on each call.

#### Tool Calling Example

Here is an end-to-end example that gives LLMs the ability to call an external API -- in this case Project Gutenberg, to search for books.

First, let's do some basic setup:

```typescript title="TypeScript SDK" expandable lines theme={null}
import type {
  FunctionCallOutputItem,
  InputsUnion1,
  OpenAIResponsesRefusalContent,
  OpenResponsesResult,
  OutputFunctionCallItem,
  OutputMessageItem,
  OutputReasoningItem,
  ResponseOutputText,
  ResponsesRequestToolFunction,
} from '@openrouter/sdk/models';
import { OpenRouter } from '@openrouter/sdk';

const OPENROUTER_API_KEY = "<OPENROUTER_API_KEY>";

// You can use any model that supports tool calling
const MODEL = "google/gemini-3-flash-preview";

const openRouter = new OpenRouter({
  apiKey: OPENROUTER_API_KEY,
});

const instructions = "You are a helpful assistant.";
const task = "What are the titles of some James Joyce books?";

const input: InputsUnion1[] = [
  {
    role: "user",
    content: task,
  }
];

function convertOutputItemToInput(
  item: OpenResponsesResult['output'][number],
): InputsUnion1 {
  if (isOutputMessageItem(item)) {
    const content = item.content.filter(isKnownMessageContent);
    if (content.length !== item.content.length) {
      throw new Error('Received an unsupported message content type');
    }
    return { ...item, content };
  }

  if (isFunctionCallOrReasoningItem(item)) {
    return item;
  }

  throw new Error(`Received an unexpected output item: ${item.type}`);
}

function isOutputMessageItem(
  item: OpenResponsesResult['output'][number],
): item is OutputMessageItem {
  return item.type === 'message';
}

function isKnownMessageContent(
  content: OutputMessageItem['content'][number],
): content is OpenAIResponsesRefusalContent | ResponseOutputText {
  return content.type === 'output_text' || content.type === 'refusal';
}

function isFunctionCallOrReasoningItem(
  item: OpenResponsesResult['output'][number],
): item is OutputFunctionCallItem | OutputReasoningItem {
  return item.type === 'function_call' || item.type === 'reasoning';
}
```

```python Python expandable lines theme={null}
import json, requests
from openai import OpenAI

OPENROUTER_API_KEY = f"<OPENROUTER_API_KEY>"

# You can use any model that supports tool calling
MODEL = "google/gemini-3-flash-preview"

openai_client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key=OPENROUTER_API_KEY,
)

instructions = "You are a helpful assistant."
task = "What are the titles of some James Joyce books?"

input_items = [
  {
    "role": "user",
    "content": task,
  }
]

```

```typescript title="TypeScript (fetch)" lines theme={null}
const instructions = 'You are a helpful assistant.';

const input: unknown[] = [
  {
    role: 'user',
    content: 'What are the titles of some James Joyce books?',
  },
];
```

```go title="Go" lines theme={null}
// You can use any model that supports tool calling
const MODEL = "google/gemini-3-flash-preview"

const instructions = "You are a helpful assistant."

var input = []any{
	map[string]any{
		"role":    "user",
		"content": "What are the titles of some James Joyce books?",
	},
}
```

```bash title="cURL" lines theme={null}
# You can use any model that supports tool calling
MODEL="google/gemini-3-flash-preview"
INSTRUCTIONS="You are a helpful assistant."
INPUT='[{"role": "user", "content": "What are the titles of some James Joyce books?"}]'
```

#### Define the Tool

Next, we define the tool that we want to call. Remember, the tool is going to get *requested* by the LLM, but the code we are writing here is ultimately responsible for executing the call and returning the results to the LLM.

```typescript title="TypeScript SDK" expandable lines theme={null}
type Book = {
  id: number;
  title: string;
  authors: { name: string }[];
};

async function searchGutenbergBooks(searchTerms: string[]): Promise<Book[]> {
  const searchQuery = searchTerms.join(' ');
  const url = 'https://gutendex.com/books';
  const response = await fetch(`${url}?search=${searchQuery}`);
  const data: unknown = await response.json();

  if (!isGutenbergResponse(data)) {
    throw new Error('Invalid response from the Gutenberg API');
  }

  return data.results.map((book) => ({
    id: book.id,
    title: book.title,
    authors: book.authors.map((author) => ({ name: author.name })),
  }));
}

const tools: ResponsesRequestToolFunction[] = [
  {
    type: 'function',
    name: 'searchGutenbergBooks',
    description:
      'Search for books in the Project Gutenberg library based on specified search terms',
    parameters: {
      type: 'object',
      properties: {
        search_terms: {
          type: 'array',
          items: {
            type: 'string',
          },
          description:
            "List of search terms to find books in the Gutenberg library (e.g. ['dickens', 'great'] to search for books by Dickens with 'great' in the title)",
        },
      },
      required: ['search_terms'],
    },
  },
];

function parseSearchTerms(argumentsJson: string): string[] {
  const args: unknown = JSON.parse(argumentsJson);

  if (
    !isRecord(args) ||
    !isStringArray(args.search_terms)
  ) {
    throw new Error('Invalid arguments for searchGutenbergBooks');
  }

  return args.search_terms;
}

function isGutenbergResponse(value: unknown): value is { results: Book[] } {
  return isRecord(value) && Array.isArray(value.results) && value.results.every(isBook);
}

function isBook(value: unknown): value is Book {
  return (
    isRecord(value) &&
    typeof value.id === 'number' &&
    typeof value.title === 'string' &&
    Array.isArray(value.authors) &&
    value.authors.every(isBookAuthor)
  );
}

function isBookAuthor(value: unknown): value is { name: string } {
  return isRecord(value) && typeof value.name === 'string';
}

function isStringArray(value: unknown): value is string[] {
  return Array.isArray(value) && value.every((item: unknown) => typeof item === 'string');
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null;
}
```

```python Python expandable lines theme={null}
def search_gutenberg_books(search_terms):
    search_query = " ".join(search_terms)
    url = "https://gutendex.com/books"
    response = requests.get(url, params={"search": search_query})

    simplified_results = []
    for book in response.json().get("results", []):
        simplified_results.append({
            "id": book.get("id"),
            "title": book.get("title"),
            "authors": book.get("authors")
        })

    return simplified_results

tools = [
  {
    "type": "function",
    "name": "search_gutenberg_books",
    "description": "Search for books in the Project Gutenberg library based on specified search terms",
    "parameters": {
      "type": "object",
      "properties": {
        "search_terms": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "description": "List of search terms to find books in the Gutenberg library (e.g. ['dickens', 'great'] to search for books by Dickens with 'great' in the title)"
        }
      },
      "required": ["search_terms"]
    }
  }
]

TOOL_MAPPING = {
    "search_gutenberg_books": search_gutenberg_books
}

```

```typescript title="TypeScript (fetch)" expandable lines theme={null}
type Book = { id: number; title: string; authors: { name: string }[] };

async function searchGutenbergBooks(searchTerms: string[]): Promise<Book[]> {
  const query = encodeURIComponent(searchTerms.join(' '));
  const response = await fetch(`https://gutendex.com/books?search=${query}`);
  const data = await response.json();
  return data.results.map((book: Book) => ({
    id: book.id,
    title: book.title,
    authors: book.authors,
  }));
}

const tools = [
  {
    type: 'function',
    name: 'search_gutenberg_books',
    description:
      'Search for books in the Project Gutenberg library based on specified search terms',
    parameters: {
      type: 'object',
      properties: {
        search_terms: {
          type: 'array',
          items: { type: 'string' },
          description:
            "List of search terms to find books in the Gutenberg library (e.g. ['dickens', 'great'] to search for books by Dickens with 'great' in the title)",
        },
      },
      required: ['search_terms'],
    },
  },
];
```

```go title="Go" lines theme={null}
type Book struct {
	ID      int    `json:"id"`
	Title   string `json:"title"`
	Authors []struct {
		Name string `json:"name"`
	} `json:"authors"`
}

func searchGutenbergBooks(searchTerms []string) ([]Book, error) {
	query := url.QueryEscape(strings.Join(searchTerms, " "))
	resp, err := http.Get("https://gutendex.com/books?search=" + query)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("Gutenberg search failed: %s", resp.Status)
	}
	var data struct {
		Results []Book `json:"results"`
	}
	if err := json.NewDecoder(resp.Body).Decode(&data); err != nil {
		return nil, err
	}
	return data.Results, nil
}

// runSearch decodes a function call's arguments and runs the search. Invalid arguments
// and failed lookups go back to the model as an error, never as an empty result.
func runSearch(arguments string) string {
	var args struct {
		SearchTerms []string `json:"search_terms"`
	}
	var result any
	if err := json.Unmarshal([]byte(arguments), &args); err != nil {
		result = map[string]string{"error": "invalid arguments: " + err.Error()}
	} else if books, err := searchGutenbergBooks(args.SearchTerms); err != nil {
		result = map[string]string{"error": err.Error()}
	} else {
		result = books
	}
	out, _ := json.Marshal(result)
	return string(out)
}

var tools = []map[string]any{
	{
		"type":        "function",
		"name":        "search_gutenberg_books",
		"description": "Search for books in the Project Gutenberg library based on specified search terms",
		"parameters": map[string]any{
			"type": "object",
			"properties": map[string]any{
				"search_terms": map[string]any{
					"type":        "array",
					"items":       map[string]any{"type": "string"},
					"description": "List of search terms to find books in the Gutenberg library (e.g. ['dickens', 'great'] to search for books by Dickens with 'great' in the title)",
				},
			},
			"required": []string{"search_terms"},
		},
	},
}
```

```bash title="cURL" lines theme={null}
search_gutenberg_books() {
  local query body
  query=$(jq -rn --arg q "$*" '$q | @uri')
  body=$(curl -sfL "https://gutendex.com/books?search=$query") || return 1
  jq '[.results[] | {id, title, authors}]' <<<"$body"
}

TOOLS=$(cat <<'EOF'
[
  {
    "type": "function",
    "name": "search_gutenberg_books",
    "description": "Search for books in the Project Gutenberg library based on specified search terms",
    "parameters": {
      "type": "object",
      "properties": {
        "search_terms": {
          "type": "array",
          "items": { "type": "string" },
          "description": "List of search terms to find books in the Gutenberg library (e.g. ['dickens', 'great'] to search for books by Dickens with 'great' in the title)"
        }
      },
      "required": ["search_terms"]
    }
  }
]
EOF
)
```

Note that the "tool" is just a normal function. We then write a JSON "spec" compatible with the OpenAI function calling parameter. We'll pass that spec to the LLM so that it knows this tool is available and how to use it. It will request the tool when needed, along with any arguments. We'll then marshal the tool call locally, make the function call, and return the results to the LLM.

#### Tool use and tool results

Let's make the first OpenRouter API call to the model:

```typescript title="TypeScript SDK" lines theme={null}
const response_1 = await openRouter.responses.send({
  responsesRequest: {
    model: MODEL,
    instructions,
    tools,
    input,
    stream: false,
  },
});

if (!('output' in response_1)) {
  throw new Error('Expected a non-streaming response');
}
```

```python Python lines theme={null}
request_1 = {
    "model": MODEL,
    "instructions": instructions,
    "tools": tools,
    "input": input_items
}

response_1 = openai_client.responses.create(**request_1)
```

```typescript title="TypeScript (fetch)" lines theme={null}
const request_1 = await fetch('https://openrouter.ai/api/v1/responses', {
  method: 'POST',
  headers: {
    Authorization: `Bearer <OPENROUTER_API_KEY>`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: MODEL,
    instructions,
    tools,
    input,
  }),
});

const data_1 = await request_1.json();
```

```go title="Go" lines theme={null}
body, _ := json.Marshal(map[string]any{
	"model":        MODEL,
	"instructions": instructions,
	"tools":        tools,
	"input":        input,
	"stream":       false,
})
req, _ := http.NewRequest("POST", "https://openrouter.ai/api/v1/responses", bytes.NewReader(body))
req.Header.Set("Authorization", "Bearer "+os.Getenv("OPENROUTER_API_KEY"))
req.Header.Set("Content-Type", "application/json")
resp, err := http.DefaultClient.Do(req)
if err != nil {
	log.Fatal(err)
}
defer resp.Body.Close()

var response1 map[string]any
json.NewDecoder(resp.Body).Decode(&response1)
if _, ok := response1["output"]; !ok {
	log.Fatalf("Expected a non-streaming response: %v", response1)
}
```

```bash title="cURL" lines theme={null}
RESPONSE_1=$(curl -s https://openrouter.ai/api/v1/responses \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -H "Content-Type: application/json" \
  -d "$(jq -n \
    --arg model "$MODEL" \
    --arg instructions "$INSTRUCTIONS" \
    --argjson tools "$TOOLS" \
    --argjson input "$INPUT" \
    '{model: $model, instructions: $instructions, tools: $tools, input: $input, stream: false}')")

echo "$RESPONSE_1" | jq -e 'has("output")' > /dev/null \
  || { echo "Expected a non-streaming response" >&2; exit 1; }
```

`response.output` contains `function_call` items with a `call_id`, `name`, and JSON-encoded `arguments`. Production code should verify that at least one exists; this example assumes one does:

```typescript title="TypeScript SDK" lines theme={null}
const toolCalls = response_1.output.filter(
  (item): item is OutputFunctionCallItem => item.type === 'function_call',
);

if (toolCalls.length === 0) {
  throw new Error('Expected the model to request a tool call');
}

// Append every output item in order so the LLM has the full context.
// It's easy to forget this step!
input.push(...response_1.output.map(convertOutputItemToInput));

// Now we process the requested tool calls, and use our book lookup tool
for (const toolCall of toolCalls) {
  if (toolCall.name !== 'searchGutenbergBooks') {
    throw new Error(`Unknown tool: ${toolCall.name}`);
  }

  const searchTerms = parseSearchTerms(toolCall.arguments);
  const toolResponse = await searchGutenbergBooks(searchTerms);
  input.push({
    type: 'function_call_output',
    callId: toolCall.callId,
    output: JSON.stringify(toolResponse),
  });
}
```

```python Python lines theme={null}
# Append the model's output items to the input array so the LLM has the full context
# It's easy to forget this step!
input_items += response_1.output

# Now we process the requested tool calls, and use our book lookup tool
for item in response_1.output:
    if item.type != "function_call":
        continue
    '''
    In this case we only provided one tool, so we know what function to call.
    When providing multiple tools, you can inspect `item.name`
    to figure out what function you need to call locally.
    '''
    tool_name = item.name
    tool_args = json.loads(item.arguments)
    tool_response = TOOL_MAPPING[tool_name](**tool_args)
    input_items.append({
      "type": "function_call_output",
      "call_id": item.call_id,
      "output": json.dumps(tool_response),
    })
```

```typescript title="TypeScript (fetch)" lines theme={null}
const toolCalls = data_1.output.filter(
  (item: { type: string }) => item.type === 'function_call',
);

// Carry every output item forward in order so the model has the full context
// It's easy to forget this step!
const input_2 = [
  ...input,
  ...data_1.output,
];

// Now we process the requested tool calls, and use our book lookup tool
for (const toolCall of toolCalls) {
  if (toolCall.name !== 'search_gutenberg_books') {
    throw new Error(`Unknown tool: ${toolCall.name}`);
  }

  const { search_terms } = JSON.parse(toolCall.arguments);
  const toolResponse = await searchGutenbergBooks(search_terms);
  input_2.push({
    type: 'function_call_output',
    call_id: toolCall.call_id,
    output: JSON.stringify(toolResponse),
  });
}
```

```go title="Go" lines theme={null}
// Append the model's output items to the input array so the LLM has the full context
// It's easy to forget this step!
output := response1["output"].([]any)
input = append(input, output...)

// Now we process the requested tool calls, and use our book lookup tool
for _, o := range output {
	item := o.(map[string]any)
	if item["type"] != "function_call" {
		continue
	}
	// In this case we only provided one tool, so we know what function to call.
	// When providing multiple tools, you can inspect item["name"]
	// to figure out what function you need to call locally.
	input = append(input, map[string]any{
		"type":    "function_call_output",
		"call_id": item["call_id"],
		"output":  runSearch(item["arguments"].(string)),
	})
}
```

```bash title="cURL" lines theme={null}
# Append the model's output items to the input array so the LLM has the full context
# It's easy to forget this step!
INPUT=$(jq -c --argjson output "$(jq -c '.output' <<<"$RESPONSE_1")" '. + $output' <<<"$INPUT")

# Now we process the requested tool calls, and use our book lookup tool
while IFS= read -r call; do
  terms=$(jq -er '.arguments | fromjson | .search_terms | join(" ")' <<<"$call") \
    || { echo "Invalid arguments for search_gutenberg_books" >&2; exit 1; }
  result=$(search_gutenberg_books "$terms") \
    || { echo "Gutenberg search failed" >&2; exit 1; }
  INPUT=$(jq -c --arg call_id "$(jq -r '.call_id' <<<"$call")" --arg output "$result" \
    '. + [{type: "function_call_output", call_id: $call_id, output: $output}]' <<<"$INPUT")
done < <(jq -c '.output[] | select(.type == "function_call")' <<<"$RESPONSE_1")
```

The input array now has:

1. Our original request
2. The LLM's reasoning items, when present, and `function_call` items
3. A `function_call_output` item with the tool result

Now, we can make a second OpenRouter API call, and hopefully get our result!

```typescript title="TypeScript SDK" lines theme={null}
const response_2 = await openRouter.responses.send({
  responsesRequest: {
    model: MODEL,
    instructions,
    input,
    tools,
    stream: false,
  },
});

if (!('output' in response_2)) {
  throw new Error('Expected a non-streaming response');
}

const finalMessage = [...response_2.output].reverse().find((item) => item.type === 'message');
console.log(finalMessage?.content.find((part) => part.type === 'output_text')?.text);
```

```python Python lines theme={null}
request_2 = {
  "model": MODEL,
  "instructions": instructions,
  "input": input_items,
  "tools": tools
}

response_2 = openai_client.responses.create(**request_2)

print(response_2.output_text)

```

```typescript title="TypeScript (fetch)" lines theme={null}
const response = await fetch('https://openrouter.ai/api/v1/responses', {
  method: 'POST',
  headers: {
    Authorization: `Bearer <OPENROUTER_API_KEY>`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: MODEL,
    instructions,
    input: input_2,
    tools,
  }),
});

const data = await response.json();
const message = [...data.output].reverse().find((item: { type: string }) => item.type === 'message');
console.log(message?.content.find((part: { type: string; text?: string }) => part.type === 'output_text')?.text);
```

```go title="Go" lines theme={null}
body2, _ := json.Marshal(map[string]any{
	"model":        MODEL,
	"instructions": instructions,
	"input":        input,
	"tools":        tools,
	"stream":       false,
})
req2, _ := http.NewRequest("POST", "https://openrouter.ai/api/v1/responses", bytes.NewReader(body2))
req2.Header.Set("Authorization", "Bearer "+os.Getenv("OPENROUTER_API_KEY"))
req2.Header.Set("Content-Type", "application/json")
resp2, err := http.DefaultClient.Do(req2)
if err != nil {
	log.Fatal(err)
}
defer resp2.Body.Close()

var response2 map[string]any
json.NewDecoder(resp2.Body).Decode(&response2)
output2, ok := response2["output"].([]any)
if !ok {
	log.Fatalf("Expected a non-streaming response: %v", response2)
}

// Print the text of the last message item
for i := len(output2) - 1; i >= 0; i-- {
	item := output2[i].(map[string]any)
	if item["type"] != "message" {
		continue
	}
	for _, p := range item["content"].([]any) {
		if part := p.(map[string]any); part["type"] == "output_text" {
			fmt.Println(part["text"])
			break
		}
	}
	break
}
```

```bash title="cURL" lines theme={null}
RESPONSE_2=$(curl -s https://openrouter.ai/api/v1/responses \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -H "Content-Type: application/json" \
  -d "$(jq -n \
    --arg model "$MODEL" \
    --arg instructions "$INSTRUCTIONS" \
    --argjson input "$INPUT" \
    --argjson tools "$TOOLS" \
    '{model: $model, instructions: $instructions, input: $input, tools: $tools, stream: false}')")

echo "$RESPONSE_2" | jq -e 'has("output")' > /dev/null \
  || { echo "Expected a non-streaming response" >&2; exit 1; }

echo "$RESPONSE_2" | jq -r '[.output[] | select(.type == "message")] | last | .content[] | select(.type == "output_text") | .text'
```

The output will be something like:

```text lines theme={null}
Here are some books by James Joyce:

*   *Ulysses*
*   *Dubliners*
*   *A Portrait of the Artist as a Young Man*
*   *Chamber Music*
*   *Exiles: A Play in Three Acts*
```

We did it! We've successfully used a tool in a prompt.

### A Simple Agentic Loop

In the example above, the calls are made explicitly and sequentially. To handle a wide variety of user inputs and tool calls, you can use an agentic loop.

Here's an example of a simple agentic loop (using the same `tools`, `instructions`, and initial `input` as above):

```typescript title="TypeScript SDK" expandable lines theme={null}
async function callLLM(input: InputsUnion1[]): Promise<OpenResponsesResult> {
  const result = await openRouter.responses.send({
    responsesRequest: {
      model: MODEL,
      instructions,
      tools,
      input,
      stream: false,
    },
  });

  if (!('output' in result)) {
    throw new Error('Expected a non-streaming response');
  }
  if (result.status !== 'completed') {
    throw new Error(result.error?.message ?? `Response ended as ${result.status}`);
  }

  // Replay every output item in order so the model keeps its full context
  input.push(...result.output.map(convertOutputItemToInput));
  return result;
}

async function getToolResponse(toolCall: OutputFunctionCallItem): Promise<FunctionCallOutputItem> {
  if (toolCall.name !== 'searchGutenbergBooks') {
    throw new Error(`Unknown tool: ${toolCall.name}`);
  }

  const searchTerms = parseSearchTerms(toolCall.arguments);
  const toolResult = await searchGutenbergBooks(searchTerms);

  return {
    type: 'function_call_output',
    callId: toolCall.callId,
    output: JSON.stringify(toolResult),
  };
}

const maxIterations = 10;
let iterationCount = 0;
let finalText: string | undefined;

while (iterationCount < maxIterations) {
  iterationCount++;
  const response = await callLLM(input);
  const toolCalls = response.output.filter(
    (item): item is OutputFunctionCallItem => item.type === 'function_call',
  );

  if (toolCalls.length === 0) {
    const message = [...response.output].reverse().find((item) => item.type === 'message');
    finalText = message?.content.find((part) => part.type === 'output_text')?.text ?? '';
    break;
  }

  for (const toolCall of toolCalls) {
    input.push(await getToolResponse(toolCall));
  }
}

if (finalText === undefined) {
  console.warn("Warning: Maximum iterations reached");
}

console.log(finalText);
```

```python Python expandable lines theme={null}
class SearchGutenbergBooksInput(BaseModel):
    search_terms: list[str] = Field(
        description="List of search terms to find books in the Gutenberg library (e.g. ['dickens', 'great'] to search for books by Dickens with 'great' in the title)"
    )

# Other tools can be added to this list without changing the agentic loop
agent_tools = [
    tool(
        name="search_gutenberg_books",
        description="Search for books in the Project Gutenberg library based on specified search terms",
        input_schema=SearchGutenbergBooksInput,
        execute=lambda params, ctx: search_gutenberg_books(params.search_terms),
    )
]

async def main():
    # call_model runs the agentic loop: it sends the request, executes any
    # requested tool calls, appends the function_call_output items, and calls
    # the model again until it answers (or the stop condition is reached).
    result = call_model(
        client,
        {
            "model": MODEL,
            "instructions": instructions,
            "input": input_items,
            "tools": agent_tools,
            "stop_when": step_count_is(10),
        },
    )
    print(await result.get_text())

asyncio.run(main())
```

```go title="Go" lines theme={null}
callLLM := func() []any {
	body, _ := json.Marshal(map[string]any{
		"model":        MODEL,
		"instructions": instructions,
		"tools":        tools,
		"input":        input,
		"stream":       false,
	})
	req, _ := http.NewRequest("POST", "https://openrouter.ai/api/v1/responses", bytes.NewReader(body))
	req.Header.Set("Authorization", "Bearer "+os.Getenv("OPENROUTER_API_KEY"))
	req.Header.Set("Content-Type", "application/json")
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		log.Fatal(err)
	}
	defer resp.Body.Close()

	var result map[string]any
	json.NewDecoder(resp.Body).Decode(&result)
	output, ok := result["output"].([]any)
	if !ok {
		log.Fatalf("Expected a non-streaming response: %v", result)
	}
	if result["status"] != "completed" {
		log.Fatalf("Response ended as %v: %v", result["status"], result["error"])
	}

	// Replay every output item in order so the model keeps its full context
	input = append(input, output...)
	return output
}

getToolResponse := func(toolCall map[string]any) map[string]any {
	if toolCall["name"] != "search_gutenberg_books" {
		log.Fatalf("Unknown tool: %v", toolCall["name"])
	}

	return map[string]any{
		"type":    "function_call_output",
		"call_id": toolCall["call_id"],
		"output":  runSearch(toolCall["arguments"].(string)),
	}
}

maxIterations := 10
finalText, done := "", false

for iterationCount := 0; iterationCount < maxIterations; iterationCount++ {
	output := callLLM()
	var toolCalls []map[string]any
	for _, o := range output {
		if item := o.(map[string]any); item["type"] == "function_call" {
			toolCalls = append(toolCalls, item)
		}
	}

	if len(toolCalls) == 0 {
		for i := len(output) - 1; i >= 0 && !done; i-- {
			item := output[i].(map[string]any)
			if item["type"] != "message" {
				continue
			}
			for _, p := range item["content"].([]any) {
				if part := p.(map[string]any); part["type"] == "output_text" {
					finalText, _ = part["text"].(string)
					break
				}
			}
			done = true
		}
		done = true
		break
	}

	for _, toolCall := range toolCalls {
		input = append(input, getToolResponse(toolCall))
	}
}

if !done {
	log.Println("Warning: Maximum iterations reached")
}

fmt.Println(finalText)
```

## Advanced patterns

[Tool Calling Best Practices](https://openrouter.ai/docs/guides/features/tool-calling-best-practices.md) covers [interleaved thinking](https://openrouter.ai/docs/guides/features/tool-calling-best-practices.md#interleaved-thinking) between tool calls, [function definition guidelines](https://openrouter.ai/docs/guides/features/tool-calling-best-practices.md#function-definition-guidelines), [streaming tool calls](https://openrouter.ai/docs/guides/features/tool-calling-best-practices.md#streaming-with-tool-calls), [tool choice configuration](https://openrouter.ai/docs/guides/features/tool-calling-best-practices.md#tool-choice-configuration), [parallel tool calls](https://openrouter.ai/docs/guides/features/tool-calling-best-practices.md#parallel-tool-calls), [multi-tool workflows](https://openrouter.ai/docs/guides/features/tool-calling-best-practices.md#multi-tool-workflows), and [reliability tracking](https://openrouter.ai/docs/guides/features/tool-calling-best-practices.md#reliability-tracking).

For more details on the Responses API input format and tool parameters, see the [Responses API reference](https://openrouter.ai/docs/api_reference/responses/overview.md).

</fetched-web-content>
````

**Tool result:**

```
REDIRECT DETECTED: The URL redirects to a location that was not fetched automatically.

    Original URL: https://ai.google.dev/gemini-api/docs/thinking
    Redirect URL (from the server's Location header — server-supplied, not verified): https://aistudio.google.com/docs/thinking
    Status: 301 Moved Permanently
```

**Tool result:**

`````
Fetched https://openrouter.ai/docs/api-reference/chat-completion from a non-preapproved source (HTTP 200 OK, text/markdown, 235243 characters, truncated to the first 39931, then a model-extracted summary of the rest; the final 95312 characters were not read — to read on, call WebFetch again with the same url and offset: 139931).
<fetched-web-content>
---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://openrouter.ai/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://openrouter.ai/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Create a chat completion

> Sends a request for a model response for the given chat conversation. Supports both streaming and non-streaming modes.



## OpenAPI

````yaml /openapi/openapi.yaml post /chat/completions
openapi: 3.1.0
info:
  contact:
    email: [email redacted]
    name: OpenRouter Support
    url: https://openrouter.ai/docs
  description: OpenAI-compatible API with additional OpenRouter features
  license:
    name: MIT
    url: https://opensource.org/licenses/MIT
  title: OpenRouter API
  version: 1.0.0
servers:
  - description: Production server
    url: https://openrouter.ai/api/v1
    x-speakeasy-server-id: production
security:
  - apiKey: []
tags:
  - description: API Key Tags endpoints
    name: API Key Tags
  - description: API key management endpoints
    name: API Keys
  - description: Analytics and usage endpoints
    name: Analytics
  - description: Anthropic Messages endpoints
    name: Anthropic Messages
  - description: BYOK endpoints
    name: BYOK
  - description: >-
      Submit, list, poll, cancel, and delete asynchronous batches of inference
      requests. See https://openrouter.ai/docs/batch-quickstart.
    name: Batch
  - description: Benchmarks endpoints
    name: Benchmarks
  - description: Chat completion endpoints
    name: Chat
  - description: Task classification market-share endpoints
    name: Classifications
  - description: Containers endpoints
    name: Containers
  - description: Credit management endpoints
    name: Credits
  - description: >-
      Public OpenRouter usage datasets. Data returned by these endpoints is
      licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/):
      reuse and republish it, including commercially, with attribution to
      OpenRouter.
    name: Datasets
  - description: Decisions endpoints
    name: Decisions
  - description: Text embedding endpoints
    name: Embeddings
  - description: Endpoint information
    name: Endpoints
  - description: External Users endpoints
    name: External Users
  - description: Files endpoints
    name: Files
  - description: Generation history endpoints
    name: Generations
  - description: Guardrail Policies endpoints
    name: Guardrail Policies
  - description: Guardrails endpoints
    name: Guardrails
  - description: Images endpoints
    name: Images
  - description: Model information endpoints
    name: Models
  - description: OAuth authentication endpoints
    name: OAuth
  - description: Observability endpoints
    name: Observability
  - description: Organization endpoints
    name: Organization
  - description: Presets endpoints
    name: Presets
  - description: Private Endpoints endpoints
    name: Private Endpoints
  - description: Private Providers endpoints
    name: Private Providers
  - description: >-
      Manage provider routing configurations for a workspace. Configure provider
      order, traffic splits, and request override rules. Authenticate with a
      management key. Enterprise private beta feature.
    name: Provider Routing
  - description: Provider information endpoints
    name: Providers
  - description: Rerank endpoints
    name: Rerank
  - description: OpenAI-compatible Responses API endpoints
    name: Responses
  - description: >-
      Management endpoints for SCIM group-to-workspace mappings, authenticated
      with a management key. These are not the SCIM 2.0 connector endpoints for
      your identity provider. In your identity provider, enter the SCIM endpoint
      URL shown when you enable provisioning under Settings > Members > SCIM
      Mappings. See
      https://openrouter.ai/docs/guides/features/scim-mappings#set-up-provisioning.
    name: SCIM
  - description: Speech-to-text endpoints
    name: STT
    x-displayName: Transcriptions
  - description: >-
      System One endpoints for models such as Jev, compatible with the TypeSafe
      SDKs. See https://openrouter.ai/docs/guides/community/typesafe-sdk.
    name: SystemOne
    x-displayName: System One
  - description: Text-to-speech endpoints
    name: TTS
    x-displayName: Speech
  - description: >-
      The catalog of server tools OpenRouter runs on behalf of a model: accepted
      `tools[].type` spellings per API format, engines and pricing, and which
      endpoints run each tool natively. See
      https://openrouter.ai/docs/guides/features/server-tools.
    name: Tools
  - description: >-
      Store host-bound secrets for a workspace or for one intern. Scope is
      selected by the API key. Responses return metadata only, never secret
      values. See https://openrouter.ai/docs/guides/ori/vault.
    name: Vault
  - description: Video Generation endpoints
    name: Video Generation
  - description: Workspaces endpoints
    name: Workspaces
  - description: Alpha feature endpoints for Decisions requests
    name: alpha.decisions
  - description: Alpha feature endpoints for Extractions requests
    name: alpha.extractions
externalDocs:
  description: OpenRouter Documentation
  url: https://openrouter.ai/docs
paths:
  /chat/completions:
    post:
      tags:
        - Chat
      summary: Create a chat completion
      description: >-
        Sends a request for a model response for the given chat conversation.
        Supports both streaming and non-streaming modes.
      operationId: sendChatCompletionRequest
      parameters:
        - description: >-
            Opt-in to surface routing metadata on the response under
            `openrouter_metadata`. Defaults to `disabled`. The legacy header
            `X-OpenRouter-Experimental-Metadata` is also accepted for backward
            compatibility.
          example: enabled
          in: header
          name: X-OpenRouter-Metadata
          required: false
          schema:
            $ref: '#/components/schemas/MetadataLevel'
      requestBody:
        content:
          application/json:
            example:
              max_tokens: 150
              messages:
                - content: You are a helpful assistant.
                  role: system
                - content: What is the capital of France?
                  role: user
              model: openai/gpt-4
              temperature: 0.7
            schema:
              $ref: '#/components/schemas/ChatRequest'
        required: true
      responses:
        '200':
          content:
            application/json:
              example:
                choices:
                  - finish_reason: stop
                    index: 0
                    message:
                      content: The capital of France is Paris.
                      role: assistant
                created: 1677652288
                id: chatcmpl-123
                model: openai/gpt-4
                object: chat.completion
                system_fingerprint: fp_44709d6fcb
                usage:
                  completion_tokens: 10
                  prompt_tokens: 25
                  total_tokens: 35
              schema:
                $ref: '#/components/schemas/ChatResult'
            text/event-stream:
              example:
                data:
                  choices:
                    - delta:
                        content: Hello
                        role: assistant
                      finish_reason: null
                      index: 0
                  created: 1677652288
                  id: chatcmpl-123
                  model: openai/gpt-4
                  object: chat.completion.chunk
              schema:
                $ref: '#/components/schemas/ChatStreamingResponse'
              x-speakeasy-sse-sentinel: '[DONE]'
          description: Successful chat completion response
        '400':
          content:
            application/json:
              example:
                error:
                  code: 400
                  message: Invalid request parameters
              schema:
                $ref: '#/components/schemas/BadRequestResponse'
          description: Bad Request - Invalid request parameters or malformed input
        '401':
          content:
            application/json:
              example:
                error:
                  code: 401
                  message: Missing Authentication header
              schema:
                $ref: '#/components/schemas/UnauthorizedResponse'
          description: Unauthorized - Authentication required or invalid credentials
        '402':
          content:
            application/json:
              example:
                error:
                  code: 402
                  message: >-
                    Insufficient credits. Add more using
                    https://openrouter.ai/credits
              schema:
                $ref: '#/components/schemas/PaymentRequiredResponse'
          description: Payment Required - Insufficient credits or quota to complete request
        '403':
          content:
            application/json:
              examples:
                guardrail-blocked:
                  summary: Guardrail blocked the request
                  value:
                    error:
                      code: 403
                      message: 'Request blocked: prompt injection patterns detected'
                      metadata:
                        patterns:
                          - ignore all previous instructions
                    openrouter_metadata:
                      attempt: 1
                      endpoints:
                        available:
                          - model: openai/gpt-4o
                            provider: OpenAI
                            selected: false
                        total: 1
                      is_byok: false
                      pipeline:
                        - data:
                            action: blocked
                            detected: true
                            engines:
                              - regex
                            patterns:
                              - ignore all previous instructions
                          guardrail_id: grd_abc123
                          guardrail_scope: api-key
                          name: regex_pi_detection
                          summary: >-
                            Blocked: prompt injection detected (1 pattern
                            matched)
                          type: guardrail
                      region: iad
                      requested: openai/gpt-4o
                      strategy: direct
                      summary: available=1
                insufficient-permissions:
                  summary: Insufficient permissions
                  value:
                    error:
                      code: 403
                      message: Only management keys can perform this operation
              schema:
                $ref: '#/components/schemas/ForbiddenResponse'
          description: >-
            Forbidden - Authentication successful but insufficient permissions,
            or a guardrail blocked the request. When guardrails block and the
            `X-OpenRouter-Metadata: enabled` header is present, the response
            includes `openrouter_metadata` with full routing context and a
            `pipeline` array containing guardrail stage details.
        '404':
          content:
            application/json:
              example:
                error:
                  code: 404
                  message: Resource not found
              schema:
                $ref: '#/components/schemas/NotFoundResponse'
          description: Not Found - Resource does not exist
        '408':
          content:
            application/json:
              example:
                error:
                  code: 408
                  message: Operation timed out. Please try again later.
              schema:
                $ref: '#/components/schemas/RequestTimeoutResponse'
          description: Request Timeout - Operation exceeded time limit
        '413':
          content:
            application/json:
              example:
                error:
                  code: 413
                  message: Request payload too large
              schema:
                $ref: '#/components/schemas/PayloadTooLargeResponse'
          description: Payload Too Large - Request payload exceeds size limits
        '422':
          content:
            application/json:
              example:
                error:
                  code: 422
                  message: Invalid argument
              schema:
                $ref: '#/components/schemas/UnprocessableEntityResponse'
          description: Unprocessable Entity - Semantic validation failure
        '429':
          content:
            application/json:
              example:
                error:
                  code: 429
                  message: Rate limit exceeded
              schema:
                $ref: '#/components/schemas/TooManyRequestsResponse'
          description: Too Many Requests - Rate limit exceeded
        '500':
          content:
            application/json:
              example:
                error:
                  code: 500
                  message: Internal Server Error
              schema:
                $ref: '#/components/schemas/InternalServerResponse'
          description: Internal Server Error - Unexpected server error
        '502':
          content:
            application/json:
              example:
                error:
                  code: 502
                  message: Provider returned error
              schema:
                $ref: '#/components/schemas/BadGatewayResponse'
          description: Bad Gateway - Provider/upstream API failure
        '503':
          content:
            application/json:
              example:
                error:
                  code: 503
                  message: Service temporarily unavailable
              schema:
                $ref: '#/components/schemas/ServiceUnavailableResponse'
          description: Service Unavailable - Service temporarily unavailable
        '524':
          content:
            application/json:
              example:
                error:
                  code: 524
                  message: Request timed out. Please try again later.
              schema:
                $ref: '#/components/schemas/EdgeNetworkTimeoutResponse'
          description: Infrastructure Timeout - Provider request timed out at edge network
        '529':
          content:
            application/json:
              example:
                error:
                  code: 529
                  message: Provider returned error
              schema:
                $ref: '#/components/schemas/ProviderOverloadedResponse'
          description: Provider Overloaded - Provider is temporarily overloaded
components:
  schemas:
    MetadataLevel:
      description: >-
        Opt-in level for surfacing routing metadata on the response under
        `openrouter_metadata`.
      enum:
        - disabled
        - enabled
      example: enabled
      type: string
    ChatRequest:
      description: Chat completion request parameters
      example:
        max_tokens: 150
        messages:
          - content: You are a helpful assistant.
            role: system
          - content: What is the capital of France?
            role: user
        model: openai/gpt-4
        temperature: 0.7
      properties:
        cache_control:
          $ref: '#/components/schemas/AnthropicCacheControlDirective'
        debug:
          $ref: '#/components/schemas/ChatDebugOptions'
        deferred_tools:
          $ref: '#/components/schemas/DeferredToolsControl'
        frequency_penalty:
          description: Frequency penalty (-2.0 to 2.0)
          example: 0
          format: double
          type:
            - number
            - 'null'
        image_config:
          $ref: '#/components/schemas/ImageConfig'
        logit_bias:
          additionalProperties:
            format: double
            type: number
          description: Token logit bias adjustments
          example:
            '50256': -100
          type:
            - object
            - 'null'
        logprobs:
          description: Return log probabilities
          example: false
          type:
            - boolean
            - 'null'
        max_completion_tokens:
          description: Maximum tokens in completion
          example: 100
          type:
            - integer
            - 'null'
        max_tokens:
          description: >-
            Maximum tokens (deprecated, use max_completion_tokens). Note: some
            providers enforce a minimum of 16.
          example: 100
          type:
            - integer
            - 'null'
        messages:
          description: List of messages for the conversation
          example:
            - content: Hello!
              role: user
          items:
            $ref: '#/components/schemas/ChatMessages'
          minItems: 1
          type: array
        metadata:
          additionalProperties:
            type: string
          description: >-
            Key-value pairs for additional object information (max 16 pairs, 64
            char keys, 512 char values)
          example:
            session_id: session-456
            user_id: user-123
          type: object
        min_p:
          description: >-
            Minimum probability threshold relative to the most likely token.
            Tokens with probability below min_p * (probability of top token) are
            filtered out. Not all providers support this parameter.
          example: 0.1
          format: double
          type:
            - number
            - 'null'
        modalities:
          description: >-
            Output modalities for the response. Supported values are "text",
            "image", and "audio".
          example:
            - text
            - image
          items:
            enum:
              - text
              - image
              - audio
            type: string
          type: array
        model:
          $ref: '#/components/schemas/ModelName'
        models:
          $ref: '#/components/schemas/ChatModelNames'
        parallel_tool_calls:
          description: >-
            Whether to enable parallel function calling during tool use. When
            true, the model may generate multiple tool calls in a single
            response.
          example: true
          type:
            - boolean
            - 'null'
        plugins:
          description: >-
            Plugins you want to enable for this request, including their
            settings.
          items:
            discriminator:
              mapping:
                alignment: '#/components/schemas/AlignmentPlugin'
                armor: '#/components/schemas/ArmorPlugin'
                auto-beta-router: '#/components/schemas/AutoBetaRouterPlugin'
                auto-router: '#/components/schemas/AutoRouterPlugin'
                context-compression: '#/components/schemas/ContextCompressionPlugin'
                file-parser: '#/components/schemas/FileParserPlugin'
                fusion: '#/components/schemas/FusionPlugin'
                jev-router: '#/components/schemas/JevRouterPlugin'
                moderation: '#/components/schemas/ModerationPlugin'
                pareto-router: '#/components/schemas/ParetoRouterPlugin'
                response-healing: '#/components/schemas/ResponseHealingPlugin'
                switchyard-router: '#/components/schemas/SwitchyardRouterPlugin'
                web: '#/components/schemas/WebSearchPlugin'
                web-fetch: '#/components/schemas/WebFetchPlugin'
              propertyName: id
            oneOf:
              - $ref: '#/components/schemas/AutoRouterPlugin'
              - $ref: '#/components/schemas/AutoBetaRouterPlugin'
              - $ref: '#/components/schemas/ModerationPlugin'
              - $ref: '#/components/schemas/WebSearchPlugin'
              - $ref: '#/components/schemas/WebFetchPlugin'
              - $ref: '#/components/schemas/FileParserPlugin'
              - $ref: '#/components/schemas/ResponseHealingPlugin'
              - $ref: '#/components/schemas/ContextCompressionPlugin'
              - $ref: '#/components/schemas/ParetoRouterPlugin'
              - $ref: '#/components/schemas/FusionPlugin'
              - $ref: '#/components/schemas/SwitchyardRouterPlugin'
              - $ref: '#/components/schemas/JevRouterPlugin'
              - $ref: '#/components/schemas/AlignmentPlugin'
              - $ref: '#/components/schemas/ArmorPlugin'
          type: array
        prediction:
          $ref: '#/components/schemas/Prediction'
        presence_penalty:
          description: Presence penalty (-2.0 to 2.0)
          example: 0
          format: double
          type:
            - number
            - 'null'
        prompt_cache_key:
          type:
            - string
            - 'null'
        prompt_cache_options:
          $ref: '#/components/schemas/PromptCacheOptions'
        provider:
          $ref: '#/components/schemas/ProviderPreferences'
        reasoning:
          description: Configuration options for reasoning models
          example:
            effort: medium
            summary: concise
          properties:
            context:
              $ref: '#/components/schemas/ReasoningContext'
            effort:
              description: Constrains effort on reasoning for reasoning models
              enum:
                - max
                - xhigh
                - high
                - medium
                - low
                - minimal
                - none
                - null
              example: medium
              type:
                - string
                - 'null'
            enabled:
              description: >-
                Enables reasoning with default settings. Defaults to being
                inferred from `effort` or `max_tokens`.
              example: true
              type: boolean
            exclude:
              description: >-
                When true, the model still reasons but the reasoning is omitted
                from the response. Defaults to false.
              example: false
              type: boolean
            max_tokens:
              description: >-
                Maximum number of tokens the model may spend on reasoning, for
                models that take a reasoning token budget instead of an effort
                level. Cannot be combined with `reasoning.effort` or the
                top-level `reasoning_effort`: a request that sets both is
                rejected with "Only one of "reasoning.effort" and
                "reasoning.max_tokens" can be specified".
              example: 2000
              type:
                - integer
                - 'null'
            mode:
              $ref: '#/components/schemas/ReasoningMode'
            summary:
              $ref: '#/components/schemas/ChatReasoningSummaryVerbosityEnum'
          type: object
        reasoning_effort:
          description: >-
            Shorthand for setting reasoning effort. Equivalent to setting
            reasoning.effort. Cannot be used simultaneously with
            reasoning.effort if they differ.
          enum:
            - max
            - xhigh
            - high
            - medium
            - low
            - minimal
            - none
            - null
          example: medium
          type:
            - string
            - 'null'
        repetition_penalty:
          description: >-
            Penalizes tokens based on how much they have already appeared in the
            text. A value of 1.0 means no penalty. Values above 1.0 penalize
            repeated tokens more strongly. Not all providers support this
            parameter.
          example: 1
          format: double
          type:
            - number
            - 'null'
        response_format:
          description: Response format configuration
          discriminator:
            mapping:
              grammar: '#/components/schemas/ChatFormatGrammarConfig'
              json_object: '#/components/schemas/ChatFormatJsonObjectConfig'
              json_schema: '#/components/schemas/ChatFormatJsonSchemaConfig'
              python: '#/components/schemas/ChatFormatPythonConfig'
              text: '#/components/schemas/ChatFormatTextConfig'
            propertyName: type
          example:
            type: json_object
          oneOf:
            - $ref: '#/components/schemas/ChatFormatTextConfig'
            - $ref: '#/components/schemas/ChatFormatJsonObjectConfig'
            - $ref: '#/components/schemas/ChatFormatJsonSchemaConfig'
            - $ref: '#/components/schemas/ChatFormatGrammarConfig'
            - $ref: '#/components/schemas/ChatFormatPythonConfig'
        route:
          $ref: '#/components/schemas/DeprecatedRoute'
        seed:
          description: Random seed for deterministic outputs
          example: 42
          type:
            - integer
            - 'null'
        service_tier:
          description: >-
            The service tier to use for processing this request. `fast` is
            accepted as an alias for `priority`. `ultrafast` prefers ultrafast
            endpoints and falls back to `priority`, then default endpoints.
          enum:
            - auto
            - default
            - fast
            - flex
            - priority
            - scale
            - ultrafast
            - null
          example: auto
          type:
            - string
            - 'null'
        session_id:
          description: >-
            A unique identifier for grouping related requests (e.g., a
            conversation or agent workflow). When provided, OpenRouter uses it
            as the sticky routing key, routing all requests in the session to
            the same provider to maximize prompt cache hits. Also used for
            observability grouping. If provided in both the request body and the
            x-session-id header, the body value takes precedence. Maximum of 256
            characters.
          maxLength: 256
          type: string
        stop:
          anyOf:
            - type: string
            - items:
                type: string
              maxItems: 4
              type: array
            - type: 'null'
          description: Stop sequences (up to 4)
          example:
            - |+

        stop_server_tools_when:
          $ref: '#/components/schemas/StopServerToolsWhen'
        stream:
          default: false
          description: Enable streaming response
          example: false
          type: boolean
        stream_options:
          $ref: '#/components/schemas/ChatStreamOptions'
        temperature:
          description: Sampling temperature (0-2)
          example: 0.7
          format: double
          type:
            - number
            - 'null'
        tool_choice:
          $ref: '#/components/schemas/ChatToolChoice'
        tools:
          description: Available tools for function calling
          example:
            - function:
                description: Get weather
                name: get_weather
              type: function
          items:
            $ref: '#/components/schemas/ChatFunctionTool'
          type: array
        top_a:
          description: >-
            Consider only tokens with "sufficiently high" probabilities based on
            the probability of the most likely token. Not all providers support
            this parameter.
          example: 0
          format: double
          type:
            - number
            - 'null'
        top_k:
          description: >-
            Limits the model to choose from the top K most likely tokens at each
            step. A value of 1 means the model will always pick the most likely
            next token. Not all providers support this parameter.
          example: 40
          type:
            - integer
            - 'null'
        top_logprobs:
          description: Number of top log probabilities to return (0-20)
          example: 5
          type:
            - integer
            - 'null'
        top_p:
          description: Nucleus sampling parameter (0-1)
          example: 1
          format: double
          type:
            - number
            - 'null'
        trace:
          $ref: '#/components/schemas/TraceConfig'
        user:
          description: >-
            Per-end-user identifier for abuse isolation. Use a stable ID, hash,
            or pseudonym. When a provider requires a user identity, OpenRouter
            folds it into the hashed identity sent upstream and never forwards
            it raw. If omitted, requests use an account-level identity, so
            provider policy blocks can affect the whole account.
          example: user-123
          type: string
      required:
        - messages
      type: object
    ChatResult:
      description: Chat completion response
      example:
        choices:
          - finish_reason: stop
            index: 0
            message:
              content: The capital of France is Paris.
              role: assistant
        created: 1677652288
        id: chatcmpl-123
        model: openai/gpt-4
        object: chat.completion
        system_fingerprint: fp_44709d6fcb
        usage:
          completion_tokens: 15
          prompt_tokens: 10
          total_tokens: 25
      properties:
        alignment:
          $ref: '#/components/schemas/Alignment'
        choices:
          description: List of completion choices
          items:
            $ref: '#/components/schemas/ChatChoice'
          type: array
        created:
          description: Unix timestamp of creation
          example: 1677652288
          type: integer
        id:
          description: Unique completion identifier
          example: chatcmpl-123
          type: string
        model:
          description: Model used for completion
          example: openai/gpt-4
          type: string
        object:
          enum:
            - chat.completion
          type: string
        openrouter_metadata:
          $ref: '#/components/schemas/OpenRouterMetadata'
        safeguard_results:
          description: >-
            The safeguard verdict for each client tool call of this response:
            OpenRouter Armor's, or the provider's own server-side safeguard
            results when it evaluated them. Present whenever a safeguard
            evaluated the response (even when nothing was flagged). Independent
            of the `openrouter_metadata` opt-in.
          items:
            anyOf:
              - $ref: '#/components/schemas/AnthropicSafeguardResult'
              - $ref: '#/components/schemas/ArmorSafeguardResult'
          type: array
        service_tier:
          description: The service tier used by the upstream provider for this request
          example: default
          type:
            - string
            - 'null'
        system_fingerprint:
          description: System fingerprint
          example: fp_44709d6fcb
          type:
            - string
            - 'null'
        usage:
          $ref: '#/components/schemas/ChatUsage'
      required:
        - id
        - choices
        - created
        - model
        - object
        - system_fingerprint
      type: object
    ChatStreamingResponse:
      example:
        data:
          choices:
            - delta:
                content: Hello
                role: assistant
              finish_reason: null
              index: 0
          created: 1677652288
          id: chatcmpl-123
          model: openai/gpt-4
          object: chat.completion.chunk
      properties:
        data:
          $ref: '#/components/schemas/ChatStreamChunk'
      required:
        - data
      type: object
    BadRequestResponse:
      description: Bad Request - Invalid request parameters or malformed input
      example:
        error:
          code: 400
          message: Invalid request parameters
      properties:
        error:
          $ref: '#/components/schemas/BadRequestResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    UnauthorizedResponse:
      description: Unauthorized - Authentication required or invalid credentials
      example:
        error:
          code: 401
          message: Missing Authentication header
      properties:
        error:
          $ref: '#/components/schemas/UnauthorizedResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    PaymentRequiredResponse:
      description: Payment Required - Insufficient credits or quota to complete request
      example:
        error:
          code: 402
          message: Insufficient credits. Add more using https://openrouter.ai/credits
      properties:
        error:
          $ref: '#/components/schemas/PaymentRequiredResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    ForbiddenResponse:
      description: Forbidden - Authentication successful but insufficient permissions
      example:
        error:
          code: 403
          message: Only management keys can perform this operation
      properties:
        error:
          $ref: '#/components/schemas/ForbiddenResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    NotFoundResponse:
      description: Not Found - Resource does not exist
      example:
        error:
          code: 404
          message: Resource not found
      properties:
        error:
          $ref: '#/components/schemas/NotFoundResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    RequestTimeoutResponse:
      description: Request Timeout - Operation exceeded time limit
      example:
        error:
          code: 408
          message: Operation timed out. Please try again later.
      properties:
        error:
          $ref: '#/components/schemas/RequestTimeoutResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    PayloadTooLargeResponse:
      description: Payload Too Large - Request payload exceeds size limits
      example:
        error:
          code: 413
          message: Request payload too large
      properties:
        error:
          $ref: '#/components/schemas/PayloadTooLargeResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    UnprocessableEntityResponse:
      description: Unprocessable Entity - Semantic validation failure
      example:
        error:
          code: 422
          message: Invalid argument
      properties:
        error:
          $ref: '#/components/schemas/UnprocessableEntityResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    TooManyRequestsResponse:
      description: Too Many Requests - Rate limit exceeded
      example:
        error:
          code: 429
          message: Rate limit exceeded
      properties:
        error:
          $ref: '#/components/schemas/TooManyRequestsResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    InternalServerResponse:
      description: Internal Server Error - Unexpected server error
      example:
        error:
          code: 500
          message: Internal Server Error
      properties:
        error:
          $ref: '#/components/schemas/InternalServerResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    BadGatewayResponse:
      description: Bad Gateway - Provider/upstream API failure
      example:
        error:
          code: 502
          message: Provider returned error
      properties:
        error:
          $ref: '#/components/schemas/BadGatewayResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    ServiceUnavailableResponse:
      description: Service Unavailable - Service temporarily unavailable
      example:
        error:
          code: 503
          message: Service temporarily unavailable
      properties:
        error:
          $ref: '#/components/schemas/ServiceUnavailableResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    EdgeNetworkTimeoutResponse:
      description: Infrastructure Timeout - Provider request timed out at edge network
      example:
        error:
          code: 524
          message: Request timed out. Please try again later.
      properties:
        error:
          $ref: '#/components/schemas/EdgeNetworkTimeoutResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    ProviderOverloadedResponse:
      description: Provider Overloaded - Provider is temporarily overloaded
      example:
        error:
          code: 529
       

[The verbatim page text stops here, 39931 of 235243 characters in; re-fetching this URL at the same offset returns the same split. What follows is a model-extracted summary, for your request, of the remaining 195312 characters (its final 95312 characters were not read at all).]
The page excerpt is a truncated OpenAPI schema fragment, so it doesn't contain several items you asked for.

**Not in the excerpt:**
- **Endpoint URL:** no path or base URL appears.
- **Auth header:** not specified.
- **Attribution headers** (HTTP-Referer, X-Title, X-OpenRouter-Title): not mentioned.
- **Reasoning parameter shape:** the excerpt has no effort values for a request-side reasoning object, no `max_tokens`, and no `exclude`.

**Tools:**
- Function tools use `type` set to `"function"` and a `function` object with `name` (max 64 characters), `description`, `parameters` (a JSON Schema object), and `strict`. Optional siblings are `defer_loading` and `cache_control`.
- Built-in server tools are also accepted, including web search, web fetch, bash, files, datetime, fusion, image generation, and subagent types.
- `tool_choice` accepts the strings `"none"`, `"auto"`, or `"required"`, or a named tool choice object or server tool choice object.

**Reasoning-related fields:**
- `reasoning_context` values: `auto`, `all_turns`, `current_turn`, or null.
- `reasoning_mode` values: `standard` or `pro`.
- Reasoning summary verbosity values: `auto`, `concise`, `detailed`, or null.
- A `configuration_update` object on system or developer messages can change reasoning effort mid-conversation, for example `reasoning.effort`.

**Provider preferences object fields:**
`allow_fallbacks`, `data_collection` (`allow` or `deny`), `enforce_distillable_text`, `ignore`, `max_price` (audio, completion, image, prompt, request), `only`, `options`, `order`, `preferred_max_latency`, `preferred_min_throughput`, `quantizations`, `require_parameters`, `sort`, `tee`, `zdr`.

**Other request-side fields:**
- `model` and a models list.
- `messages`, with roles `system`, `developer`, `user`, `assistant`, and `tool`.
- `plugins`, including `web`, `web-fetch`, `file-parser`, `response-healing`, `context-compression`, `moderation`, `auto-router`, `pareto-router`, and others.
- `prediction`.
- `prompt_cache` options (`mode: "explicit"`, `ttl`).
- `response_format` types: `text`, `json_object`, `json_schema`, `grammar`, `python`.
- `stream_options`, with `include_usage` deprecated.
- `trace` metadata and `debug` options (`echo_upstream_body`).
- `image_config`.
- `deferred_tools` (protocol `v1`, profile `portable` or `universal`, validation `runtime`).
- Top-level `cache_control` with `type: "ephemeral"` and `ttl` of `5m` or `1h`.

For the endpoint, auth, attribution headers, and reasoning effort/max_tokens/exclude details, you'll need the full document or the relevant section of the API reference.
</fetched-web-content>
`````

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/docs/models",
 "prompt": "List every model code shown on this page (exact strings such as gemini-... ), their stable/preview/experimental status, and any link to a page for a \"Gemini 4\" model, including \"Hydrogen\" if present. Quote exact model codes and state plainly if no Gemini 4 model appears."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/docs/function-calling",
 "prompt": "From the REST tab: exact JSON for tools/functionDeclarations (is the schema field \"parameters\" or \"parametersJsonSchema\"? which JSON Schema keywords are supported, e.g. additionalProperties, enum), toolConfig.functionCallingConfig mode values, how functionCall is returned (name, args, id) and how to send functionResponse back (role value, part shape, name/response/id). Also any statement about thought signatures. Quote exact field names."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/docs/thinking",
 "prompt": "Report exactly: thinkingConfig fields (thinkingLevel values and which models support them; thinkingBudget values and which models); which models each applies to, including any Gemini 3 or Gemini 4 model names; any recommendation about leaving temperature at default; usage field for thought tokens. Quote exact strings."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/docs/thought-signatures",
 "prompt": "Answer: must the model's full content (all parts including thoughtSignature) be sent back unchanged in the next request? Is anything else required for multi-turn function calling (parallel calls, sequential calls, where signatures appear, whether signatures on text parts matter)? Quote exact statements and field names."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/api-reference/generate-content",
 "prompt": "Report exactly: the URL form and auth header for generateContent; systemInstruction shape; tools/toolConfig/functionCallingConfig; generationConfig.thinkingConfig; the response fields candidates[].content.parts, candidates[].finishReason enum values, usageMetadata field names (promptTokenCount, candidatesTokenCount, thoughtsTokenCount, cachedContentTokenCount, totalTokenCount), promptFeedback.blockReason. Quote exact names and enum values."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://openrouter.ai/docs/api-reference/chat-completion",
 "prompt": "From this OpenAPI page, report exactly: the ChatChoice schema (finish_reason enum values, message fields), ChatUsage schema (field names including prompt_tokens_details.cached_tokens, completion_tokens_details.reasoning_tokens, cost), ChatMessages/assistant message schema with tool_calls and reasoning_details, tool message schema, ChatToolChoice values, and the error response bodies (ErrorData schemas, and how an in-stream error appears: finish_reason \"error\" or an error field in a chunk). Quote exact names.",
 "offset": 139931
}
```

**Tool result:**

```
Fetched https://aistudio.google.com/docs/thought-signatures from a non-preapproved source (HTTP 200 OK, text/markdown, 1314 characters).
<fetched-web-content>
> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Thought signatures

The Interactions API makes it easier to work with thought signatures because it
manages reasoning at the API level. To learn more about configuring model
thinking, managing stateless thought steps, and viewing summaries, see the
[Gemini thinking](/docs/thinking#signatures) guide.

When you use the Interactions API, you don't need to manually extract or pass
signatures on individual content parts. The API simplifies signature
management in two key ways:

* **Automatic state management:** In stateful mode (`store: true`), the server
  manages conversation context automatically. It stores and passes thought
  signatures between turns so you don't have to track them.
* **Dedicated thought steps:** In stateless mode, internal reasoning is
  isolated into dedicated `thought` steps in the `steps` array. Signatures stay
  cleanly inside these steps instead of attaching to user inputs, model text
  outputs, or function calls.


</fetched-web-content>
```

**Tool result:**

```
Fetched https://aistudio.google.com/docs/models from a non-preapproved source (HTTP 200 OK, text/markdown, 30601 characters).
<fetched-web-content>
> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Models

Not sure where to start? Read [Choosing a model](/docs/choosing-a-model) to
compare reasoning depth, speed, and cost across Gemini models, or see
[Latest Gemini models](/docs/latest-model).

## Gemini 4 {#gemini-4}

Gemini 4 Carbon — Our strongest reasoning model, built for complex software engineering, multimodal knowledge work, scientific reasoning, and cybersecurity defense.

*   *Model code* **gemini-4-carbon**
*   *Context* **1M tokens**
*   *Max output* **64K / 1M tokens**
*   *Modalities* **Text, Image, Audio, Video, Documents (PDF, Office, OpenDocument)**

[Try in AI Studio](https://aistudio.google.com/prompts/new_chat?model=gemini-4-carbon) [/docs/models/gemini-4-carbon](/docs/models/gemini-4-carbon)

Gemini 4 Neon — Frontier-level intelligence with fast end-to-end task completion across complex software engineering, knowledge work, and science workflows.

*   *Model code* **gemini-4-neon**
*   *Context* **1M tokens**
*   *Max output* **64K / 1M tokens**
*   *Modalities* **Text, Image, Audio, Video, Documents (PDF, Office, OpenDocument)**

[Try in AI Studio](https://aistudio.google.com/prompts/new_chat?model=gemini-4-neon) [/docs/models/gemini-4-neon](/docs/models/gemini-4-neon)

Gemini 4 Hydrogen — Brings cutting-edge intelligence to everyone, with speed and efficiency for everyday coding and agentic workflows.

*   *Model code* **gemini-4-hydrogen**
*   *Context* **1M tokens**
*   *Max output* **64K / 1M tokens**
*   *Modalities* **Text, Image, Audio, Video, Documents (PDF, Office, OpenDocument)**

[Try in AI Studio](https://aistudio.google.com/prompts/new_chat?model=gemini-4-hydrogen) [/docs/models/gemini-4-hydrogen](/docs/models/gemini-4-hydrogen)

Gemini Live 1 — Production real-time conversational audio and video model across 70+ languages and over 2,000 expressive voices with configurable thinking and WebRTC support.

*   *Model code* **gemini-live-1**
*   *API* **Live Interactions (WebRTC/WS) & BidiGenerateContent**
*   *Context* **128K tokens**
*   *Max output* **64K tokens**
*   *Modalities* **Audio, Video, Image, Text**

[Try in AI Studio](https://aistudio.google.com/live?model=gemini-live-1) [/docs/models/gemini-live-1](/docs/models/gemini-live-1)

Gemini Live Duplex 1 — Full-duplex audio-visual peer released on v1beta that listens, sees 1 FPS live video, and speaks simultaneously with backchannels and smooth barge-in.

*   *Model code* **gemini-live-duplex-1**
*   *Release* **v1beta (Free & Paid tiers)**
*   *API* **Live Interactions (WebRTC & WebSocket) only**
*   *Modalities* **Streaming Audio & 1 FPS Video**

[Try in AI Studio](https://aistudio.google.com/live?model=gemini-live-duplex-1) [/docs/models/gemini-live-duplex-1](/docs/models/gemini-live-duplex-1)

Gemini 4 Live Translate — Real-time speech-to-speech translation across 70+ languages, starting in under two seconds with instant voice replication or over 2,000 preset voices.

*   *Model code* **gemini-4-live-translate**
*   *API* **Live API (WebSocket) only**
*   *Context* **16K tokens**
*   *Max output* **32K tokens**
*   *Modalities* **Audio input (speech); Audio & Text (transcript) output**

[Try in AI Studio](https://aistudio.google.com/live?model=gemini-4-live-translate) [/docs/models/gemini-4-live-translate](/docs/models/gemini-4-live-translate)

## All Gemini 4 models {#all-gemini-4-models}

> **Caution:**
> 
> `gemini-4-argon` is [deprecated](/docs/deprecations#gemini-4-models) and is no
> longer available to select in Google AI Studio. Effective December 15, 2026, API
> requests to `gemini-4-argon` from existing projects automatically route to
> [`gemini-4-carbon`](/docs/models/gemini-4-carbon) at
> [Gemini 4 Carbon rates](/docs/pricing#gemini-4-carbon). New projects cannot
> call `gemini-4-argon`. Update your model string to `gemini-4-carbon`, or
> use [`gemini-4-neon`](/docs/models/gemini-4-neon) for faster responses. Review
> the
> [Gemini 4 Carbon migration guide](/docs/whats-new-gemini-4-carbon#migrate-from-gemini-4-argon)
> or the
> [Gemini 4 Neon migration guide](/docs/whats-new-gemini-4-neon#migrate-from-gemini-4).

<table>
<thead>
<tr>
<th>

Model

</th>
<th>

Endpoint

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Gemini 4 Carbon](/docs/models/gemini-4-carbon)

</th>
<th>

`gemini-4-carbon`

</th>
</tr>
<tr>
<td>

[Gemini 4 Neon](/docs/models/gemini-4-neon)

</td>
<td>

`gemini-4-neon`

</td>
</tr>
<tr>
<td>

[Gemini 4 Hydrogen](/docs/models/gemini-4-hydrogen)

</td>
<td>

`gemini-4-hydrogen`

</td>
</tr>
<tr>
<td>

[Gemini Live 1](/docs/models/gemini-live-1) (Live Interactions API and `BidiGenerateContent`)

</td>
<td>

`gemini-live-1`

</td>
</tr>
<tr>
<td>

[Gemini Live Duplex 1](/docs/models/gemini-live-duplex-1) (Live Interactions API, `v1beta`)

</td>
<td>

`gemini-live-duplex-1`

</td>
</tr>
<tr>
<td>

[Gemini 4 Live](/docs/models/gemini-4-live) (Live API / WebSocket only)

</td>
<td>

`gemini-4-live`

</td>
</tr>
<tr>
<td>

[Gemini 4 Live Translate](/docs/models/gemini-4-live-translate) (Live API / WebSocket only; audio input)

</td>
<td>

`gemini-4-live-translate`

</td>
</tr>
</tbody>
</table>

## Gemini 3 {#gemini-3}

[Gemini 3.8 Flash](/docs/models/gemini-3.8-flash) — Stable — Our previous-generation Flash model for software engineering, autonomous agents, and complex enterprise workflows.

[Gemini 3.8 Live](/docs/models/gemini-3.8-live) — Stable — Previous-generation Live API model for low-latency voice agent experiences.

[Gemini 3.8 Live Extended Thinking](/docs/models/gemini-3.8-live-extended-thinking) — Stable — Previous-generation Live API model with background reasoning for voice interactions.

[Gemini 3.8 Flash TTS](/docs/models/gemini-3.8-flash-tts) — New — Flagship creative text-to-speech model for studio-grade voice fidelity, expressive acting, Voice design, and Voice replication.

[Gemini 3.8 Flash-Lite TTS](/docs/models/gemini-3.8-flash-lite-tts) — New — Fast, cost-efficient text-to-speech model for high-volume production, real-time voice agent cascades, and Voice replication.

[Gemini 3.6 Flash](/docs/models/gemini-3.6-flash) — Stable — Our previous-generation Flash model, balancing speed and multimodal capabilities across general agentic and everyday tasks.

[Gemini 3.5 Flash-Lite](/docs/models/gemini-3.5-flash-lite) — Stable — Our fastest, most cost-effective 3.5 model for high-throughput execution.

[Gemini 3.1 Flash-Lite](/docs/models/gemini-3.1-flash-lite) — Stable — Frontier-class performance rivaling larger models at a fraction of the cost.

[Nano Banana 3](/docs/models/gemini-nano-banana-3) — New — Image generation and editing model with native alpha transparency, layer decomposition, and object segmentation across 1K, 2K, 4K, and 8K resolutions.

[Nano Banana 2.1](/docs/models/gemini-nano-banana-2.1) — Stable — High-efficiency image generation and editing model with improved visual quality, typography, and multi-turn consistency.

[Nano Banana 2](/docs/models/gemini-3.1-flash-image) — Stable — Powerful, high-efficiency image generation and editing, optimized for speed and high-volume use cases.

[Nano Banana 2 Lite](/docs/models/gemini-3.1-flash-lite-image) — Stable — Ultra-low latency and cost-effective image generation and editing, designed for high-volume interactive use cases.

[Nano Banana Pro](/docs/models/gemini-3-pro-image) — Stable — State-of-the-art image generation and editing models for highly contextual native image creation.

[Gemini Transcribe 1](/docs/models/gemini-transcribe-1) — New — Speech-to-text model for pre-recorded audio up to 8 hours with word-level timestamps, speaker diarization, 1,000-term custom vocabulary, and Smart transcription.

[Gemini Transcribe Live 1](/docs/models/gemini-transcribe-live-1) — New — Low-latency real-time streaming speech-to-text model on the Live API with 8 kHz telephony support, custom vocabulary, and Smart transcription.

[Gemini 3.5 Transcribe](/docs/models/gemini-3.5-transcribe) — Stable — Previous-generation speech-to-text model. We recommend updating to Gemini Transcribe 1 or Gemini Transcribe Live 1.

[Gemini Omni Flash](/docs/models/gemini-omni-flash) — New — Generate and edit up to 15 seconds of video with native audio, keyframe interpolation, video extension, and character consistency.

[Genie 4](/docs/models/genie-4) — New — Stream real-time, steerable 24 fps interactive worlds with synchronized 48 kHz stereo audio over WebRTC and WebSockets.

[Lyria 4](/docs/models/lyria-4) — New — Generate 48 kHz stereo songs up to 5 minutes from text or instrumental audio references, and iteratively edit tracks and single stems.

[Gemini 3 Flash](/docs/models/gemini-3-flash-preview) — Preview — Frontier-class performance rivaling larger models at a fraction of the cost.

[Gemini 3.5 Live Translate](/docs/models/gemini-3.5-live-translate-preview) — Preview — Previous-generation real-time speech-to-speech translation model. We recommend updating to Gemini 4 Live Translate.

[Gemini 3.1 Flash Live](/docs/models/gemini-3.1-flash-live-preview) — Preview — Legacy Live API preview model. We recommend updating to Gemini Live 1.

[Gemini 3.1 Flash TTS](/docs/models/gemini-3.1-flash-tts-preview) — Preview — Legacy TTS preview model. We recommend updating to Gemini 3.8 Flash TTS or Gemini 3.8 Flash-Lite TTS.

## All Gemini 3 models {#all-gemini-3-models}

<table>
<thead>
<tr>
<th>

Model

</th>
<th>

Endpoint

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Gemini 3.8 Flash](/docs/models/gemini-3.8-flash)

</th>
<th>

`gemini-3.8-flash`

</th>
</tr>
<tr>
<td>

[Gemini 3.8 Live](/docs/models/gemini-3.8-live)

</td>
<td>

`gemini-3.8-live`

</td>
</tr>
<tr>
<td>

[Gemini 3.8 Live Extended Thinking](/docs/models/gemini-3.8-live-extended-thinking)

</td>
<td>

`gemini-3.8-live-extended-thinking`

</td>
</tr>
<tr>
<td>

[Gemini 3.8 Flash TTS](/docs/models/gemini-3.8-flash-tts)

</td>
<td>

`gemini-3.8-flash-tts`

</td>
</tr>
<tr>
<td>

[Gemini 3.8 Flash-Lite TTS](/docs/models/gemini-3.8-flash-lite-tts)

</td>
<td>

`gemini-3.8-flash-lite-tts`

</td>
</tr>
<tr>
<td>

[Gemini 3.6 Flash](/docs/models/gemini-3.6-flash)

</td>
<td>

`gemini-3.6-flash`

</td>
</tr>
<tr>
<td>

[Gemini 3.5 Flash-Lite](/docs/models/gemini-3.5-flash-lite)

</td>
<td>

`gemini-3.5-flash-lite`

</td>
</tr>
<tr>
<td>

[Gemini 3.1 Flash-Lite](/docs/models/gemini-3.1-flash-lite)

</td>
<td>

`gemini-3.1-flash-lite`

</td>
</tr>
<tr>
<td>

[Nano Banana 3](/docs/models/gemini-nano-banana-3)

</td>
<td>

`gemini-nano-banana-3`

</td>
</tr>
<tr>
<td>

[Nano Banana 2.1](/docs/models/gemini-nano-banana-2.1)

</td>
<td>

`gemini-nano-banana-2.1`

</td>
</tr>
<tr>
<td>

[Nano Banana 2](/docs/models/gemini-3.1-flash-image)

</td>
<td>

`gemini-3.1-flash-image`

</td>
</tr>
<tr>
<td>

[Nano Banana 2 Lite](/docs/models/gemini-3.1-flash-lite-image)

</td>
<td>

`gemini-3.1-flash-lite-image`

</td>
</tr>
<tr>
<td>

[Nano Banana Pro](/docs/models/gemini-3-pro-image)

</td>
<td>

`gemini-3-pro-image`

</td>
</tr>
<tr>
<td>

[Gemini 3.5 Transcribe](/docs/models/gemini-3.5-transcribe)

</td>
<td>

`gemini-3.5-transcribe`   
`gemini-3.5-transcribe-live`

</td>
</tr>
<tr>
<td>

[Gemini Omni Flash](/docs/models/gemini-omni-flash)

</td>
<td>

`gemini-omni-1.2-flash`

</td>
</tr>
<tr>
<td>

[Gemini 3.1 Pro](/docs/models/gemini-3.1-pro-preview)

</td>
<td>

`gemini-3.1-pro-preview`

</td>
</tr>
<tr>
<td>

[Gemini 3 Flash](/docs/models/gemini-3-flash-preview)

</td>
<td>

`gemini-3-flash-preview`

</td>
</tr>
<tr>
<td>

[Gemini 3.5 Live Translate](/docs/models/gemini-3.5-live-translate-preview)

</td>
<td>

`gemini-3.5-live-translate-preview`

</td>
</tr>
<tr>
<td>

[Gemini 3.1 Flash Live](/docs/models/gemini-3.1-flash-live-preview)

</td>
<td>

`gemini-3.1-flash-live-preview`

</td>
</tr>
<tr>
<td>

[Gemini 3.1 Flash TTS](/docs/models/gemini-3.1-flash-tts-preview)

</td>
<td>

`gemini-3.1-flash-tts-preview`

</td>
</tr>
</tbody>
</table>

## Gemini 2.5 Flash {#gemini-25-flash}

> **Caution:**
> 
>  `gemini-2.5-flash` is
> [deprecated](/docs/deprecations#gemini-2.5-flash-models) and no longer available
> to select in Google AI Studio. API requests to `gemini-2.5-flash` automatically
> route to its replacement,
> [`gemini-3.5-flash-lite`](/docs/models/gemini-3.5-flash-lite). Update your model
> string to `gemini-3.5-flash-lite` and review the
> [Gemini 3.5 Flash-Lite migration guide](/docs/whats-new-gemini-3.6#migrate-to-gemini-3-5-flash-lite).

<table>
<thead>
<tr>
<th>

Model

</th>
<th>

Description

</th>
<th>

Endpoint

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Nano Banana](/docs/models/gemini-2.5-flash-image)

</th>
<th>

State-of-the-art native image generation and editing designed for fast,
creative workflows.

</th>
<th>

`gemini-2.5-flash-image`

</th>
</tr>
<tr>
<td>

[Gemini 2.5 Flash Live](/docs/models/gemini-2.5-flash-native-audio-preview-12-2025)

</td>
<td>

Optimized for real-time conversational agents with sub-second native audio
streaming.

</td>
<td>

`gemini-2.5-flash-native-audio-preview-12-2025`

</td>
</tr>
<tr>
<td>

[Gemini 2.5 Flash TTS](/docs/models/gemini-2.5-flash-preview-tts)

</td>
<td>

Controllable text-to-speech audio generation with fine control over style
and pacing.

</td>
<td>

`gemini-2.5-flash-preview-tts`

</td>
</tr>
</tbody>
</table>

## Gemini 2.5 Flash-Lite {#gemini-25-flash-lite}

> **Note:**
> 
>  To ensure reliable performance for everyone, we are
> limiting access to the 2.5 models to users who have actively used them in the
> past. `gemini-2.5-flash-lite` is not deprecated and will continue to be served
> until further notice through the API. For any new projects, use our latest
> models: Gemini 4 Hydrogen or 3.5 Flash-Lite. This helps us maintain sufficient
> capacity for both ongoing legacy workflows and new applications.

<table>
<thead>
<tr>
<th>

Model

</th>
<th>

Description

</th>
<th>

Endpoint

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Gemini 2.5 Flash-Lite](/docs/models/gemini-2.5-flash-lite)

</th>
<th>

The fastest and most budget-friendly multimodal model in the 2.5 family.

</th>
<th>

`gemini-2.5-flash-lite`

</th>
</tr>
</tbody>
</table>

## Gemini 2.5 Pro {#gemini-25-pro}

> **Caution:**
> 
>  `gemini-2.5-pro` is
> [deprecated](/docs/deprecations#gemini-2.5-pro-models) and no longer available
> to select in Google AI Studio. API requests to `gemini-2.5-pro` automatically
> route to its replacement, [`gemini-3.8-flash`](/docs/models/gemini-3.8-flash).
> Update your model string to `gemini-3.8-flash` and review the
> [Gemini 3.8 Flash migration guide](/docs/whats-new-gemini-3.8#migrate-to-gemini-3-8-flash).

<table>
<thead>
<tr>
<th>

Model

</th>
<th>

Description

</th>
<th>

Endpoint

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Gemini 2.5 Pro TTS](/docs/models/gemini-2.5-pro-preview-tts)

</th>
<th>

High-fidelity speech synthesis optimized for quality in structured workflows
like podcasts and audiobooks.

</th>
<th>

`gemini-2.5-pro-preview-tts`

</th>
</tr>
</tbody>
</table>

## Audio models {#audio-models}

*This section contains all audio models, including ones that may already be
listed in other sections*

<table>
<thead>
<tr>
<th>

Model

</th>
<th>

Description

</th>
<th>

Endpoint

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Gemini Live 1](/docs/models/gemini-live-1)

</th>
<th>

Production real-time conversational audio and video model across 70+
languages and over 2,000 expressive voices with configurable thinking
levels. Supports the **Live Interactions API (WebRTC and WebSocket)** and
**`BidiGenerateContent` (WebSocket)**.

</th>
<th>

`gemini-live-1`

</th>
</tr>
<tr>
<td>

[Gemini Live Duplex 1](/docs/models/gemini-live-duplex-1)

</td>
<td>

Full-duplex audio-visual peer model released on `v1beta`, supporting overlapping speech,
backchannels, smooth barge-in, and continuous 1 FPS live vision (optimized
for English with preset voices; performance, consistency, and voice quality
in other languages may vary; not for always-on apps).
**Live Interactions API (WebRTC and WebSocket) only**.

</td>
<td>

`gemini-live-duplex-1`

</td>
</tr>
<tr>
<td>

[Gemini 4 Live](/docs/models/gemini-4-live)

</td>
<td>

Unified real-time multimodal audio model with fast default responses,
configurable thinking levels, over 2,000 expressive voices, and Proactive
Video. **Live API (WebSocket) only** (`BidiGenerateContent`;
does not support `generateContent` or the Interactions API).

</td>
<td>

`gemini-4-live`

</td>
</tr>
<tr>
<td>

[Gemini 4 Live Translate](/docs/models/gemini-4-live-translate)

</td>
<td>

Real-time speech-to-speech translation across 70+ languages, starting in
under two seconds with instant voice replication or over 2,000 preset
voices. **Live API (WebSocket) only** (`BidiGenerateContent`) with
**audio-only input**; does not support `generateContent` or the Interactions
API.

</td>
<td>

`gemini-4-live-translate`

</td>
</tr>
<tr>
<td>

[Gemini Transcribe 1](/docs/models/gemini-transcribe-1)

</td>
<td>

Speech-to-text model for pre-recorded audio up to 8 hours with word-level
timestamps, 8-speaker diarization, 1,000-term custom vocabulary, and Smart
transcription across up to 93 languages.

</td>
<td>

`gemini-transcribe-1`

</td>
</tr>
<tr>
<td>

[Gemini Transcribe Live 1](/docs/models/gemini-transcribe-live-1)

</td>
<td>

Low-latency streaming speech-to-text model on the Live API supporting 8 kHz
and 16 kHz PCM audio, 1,000-term custom vocabulary, and Smart transcription
across 88 languages.

</td>
<td>

`gemini-transcribe-live-1`

</td>
</tr>
<tr>
<td>

[Gemini 3.8 Live](/docs/models/gemini-3.8-live)

</td>
<td>

Previous-generation Live API model for low-latency voice agent experiences.
We recommend updating to Gemini Live 1.

</td>
<td>

`gemini-3.8-live`

</td>
</tr>
<tr>
<td>

[Gemini 3.8 Live Extended Thinking](/docs/models/gemini-3.8-live-extended-thinking)

</td>
<td>

Previous-generation Live API model with background reasoning for voice
interactions. We recommend updating to Gemini Live 1.

</td>
<td>

`gemini-3.8-live-extended-thinking`

</td>
</tr>
<tr>
<td>

[Gemini 3.8 Flash TTS](/docs/models/gemini-3.8-flash-tts)

</td>
<td>

Flagship creative text-to-speech model for studio-grade voice fidelity,
expressive acting, and regional dialects across 130 languages.

</td>
<td>

`gemini-3.8-flash-tts`

</td>
</tr>
<tr>
<td>

[Gemini 3.8 Flash-Lite TTS](/docs/models/gemini-3.8-flash-lite-tts)

</td>
<td>

Fast, cost-efficient text-to-speech model built for high-throughput
production workloads across 101 languages.

</td>
<td>

`gemini-3.8-flash-lite-tts`

</td>
</tr>
<tr>
<td>

[Gemini 3.1 Flash Live](/docs/models/gemini-3.1-flash-live-preview)

</td>
<td>

Legacy audio-to-audio preview model. We recommend updating to Gemini Live 1.

</td>
<td>

`gemini-3.1-flash-live-preview`

</td>
</tr>
<tr>
<td>

[Gemini 3.1 Flash TTS](/docs/models/gemini-3.1-flash-tts-preview)

</td>
<td>

Legacy text-to-speech preview model. We recommend updating to Gemini 3.8
Flash TTS or Gemini 3.8 Flash-Lite TTS.

</td>
<td>

`gemini-3.1-flash-tts-preview`

</td>
</tr>
<tr>
<td>

[Gemini 2.5 Flash Live](/docs/models/gemini-2.5-flash-native-audio-preview-12-2025)

</td>
<td>

Legacy Live API preview model for bidirectional voice and video agents
(scheduled shutdown March 31, 2027). We recommend updating to Gemini Live 1.

</td>
<td>

`gemini-2.5-flash-native-audio-preview-12-2025`

</td>
</tr>
<tr>
<td>

[Gemini 2.5 Flash TTS](/docs/models/gemini-2.5-flash-preview-tts)

</td>
<td>

Fast and controllable text-to-speech for low-latency, cost-efficient
applications and real-time assistants.

</td>
<td>

`gemini-2.5-flash-preview-tts`

</td>
</tr>
<tr>
<td>

[Gemini 2.5 Pro TTS](/docs/models/gemini-2.5-pro-preview-tts)

</td>
<td>

High-fidelity speech synthesis optimized for quality in structured workflows
like podcasts and audiobooks.

</td>
<td>

`gemini-2.5-pro-preview-tts`

</td>
</tr>
</tbody>
</table>

## Generative media models {#generative-media-models}

*This section contains all generative media models, including ones that may
already be listed in other sections*

<table>
<thead>
<tr>
<th>

Model

</th>
<th>

Description

</th>
<th>

Endpoint

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Nano Banana 3](/docs/models/gemini-nano-banana-3)

</th>
<th>

Image generation and editing model with native alpha transparency, layer
decomposition, and object segmentation across 1K, 2K, 4K, and 8K
resolutions.

</th>
<th>

`gemini-nano-banana-3`

</th>
</tr>
<tr>
<td>

[Nano Banana 2.1](/docs/models/gemini-nano-banana-2.1)

</td>
<td>

High-efficiency image generation and editing model with improved visual
quality, typography, and multi-turn consistency.

</td>
<td>

`gemini-nano-banana-2.1`

</td>
</tr>
<tr>
<td>

[Nano Banana 2](/docs/models/gemini-3.1-flash-image)

</td>
<td>

High-efficiency production-scale visual creation, combining the intelligence
of the Gemini 3 series with lightning-fast generation speeds.

</td>
<td>

`gemini-3.1-flash-image`

</td>
</tr>
<tr>
<td>

[Nano Banana 2 Lite](/docs/models/gemini-3.1-flash-lite-image)

</td>
<td>

Our fastest and cheapest Gemini image model, engineered for velocity and
scale where speed and cost are the primary operational constraints. Not
optimized for multiple reference inputs or multi-turn sequential editing.

</td>
<td>

`gemini-3.1-flash-lite-image`

</td>
</tr>
<tr>
<td>

[Nano Banana Pro](/docs/models/gemini-3-pro-image)

</td>
<td>

A professional design engine with a reasoning core for studio-quality 4K
visuals, complex layouts, and precise text rendering.

</td>
<td>

`gemini-3-pro-image`

</td>
</tr>
<tr>
<td>

[Genie 4](/docs/models/genie-4)

</td>
<td>

Real-time interactive world generation streaming 24 fps 16:9 video with
synchronized 48 kHz stereo audio over WebRTC and WebSockets.

</td>
<td>

`genie-4`

</td>
</tr>
<tr>
<td>

[Gemini Omni Flash](/docs/models/gemini-omni-flash)

</td>
<td>

Fast video generation and editing up to 15 seconds with native audio,
keyframe interpolation, and video extension.

</td>
<td>

`gemini-omni-1.2-flash`

</td>
</tr>
<tr>
<td>

[Nano Banana](/docs/models/gemini-2.5-flash-image)

</td>
<td>

State-of-the-art native image generation and editing designed for fast,
creative workflows.

</td>
<td>

`gemini-2.5-flash-image`

</td>
</tr>
<tr>
<td>

Imagen 4 (Shut down)

</td>
<td>

Text-to-image model featuring fast and ultra-fast generation (shut down).

</td>
<td>

`imagen-4.0-generate`

</td>
</tr>
</tbody>
</table>

## Music generation models {#music-models}

*This section contains all music generation models, including ones that may
already be listed in other sections*

<table>
<thead>
<tr>
<th>

Model

</th>
<th>

Description

</th>
<th>

Endpoint

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Lyria 4](/docs/models/lyria-4)

</th>
<th>

Generate 48 kHz stereo songs (roughly 45 seconds to 5 minutes) from text or
purely instrumental audio references, and iteratively edit songs and single
stems.

</th>
<th>

`lyria-4`

</th>
</tr>
<tr>
<td>

[Lyria 3.5](/docs/models/lyria-3.5)

</td>
<td>

Previous-generation music generation model supporting full-length songs from
text or image inputs.

</td>
<td>

`lyria-3.5`

</td>
</tr>
<tr>
<td>

[Lyria 3 Clip](/docs/models/lyria-3-clip-preview)

</td>
<td>

Optimized for generating short musical clips, loops, and previews up to 30
seconds.

</td>
<td>

`lyria-3-clip-preview`

</td>
</tr>
<tr>
<td>

[Lyria 3 Pro](/docs/models/lyria-3-pro-preview)

</td>
<td>

Previous generation music generation model for full-length songs.

</td>
<td>

`lyria-3-pro-preview`

</td>
</tr>
</tbody>
</table>

## Tool and agent models {#tool-and-agent-models}

<table>
<thead>
<tr>
<th>

Model

</th>
<th>

Description

</th>
<th>

Endpoint

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Gemini Deep Research](/docs/models/deep-research-preview-04-2026)

</th>
<th>

An agentic model that autonomously plans and executes multi-step research
across hundreds of sources to produce cited, interactive reports.

</th>
<th>

`deep-research-preview-04-2026`

</th>
</tr>
<tr>
<td>

[Gemini Deep Research Max](/docs/models/deep-research-max-preview-04-2026)

</td>
<td>

Maximum comprehensiveness for automated context gathering and synthesis
across hundreds of sources.

</td>
<td>

`deep-research-max-preview-04-2026`

</td>
</tr>
<tr>
<td>

[Antigravity Agent](/docs/models/antigravity-preview-09-2026)

</td>
<td>

A general-purpose managed agent that autonomously plans, reasons, runs code,
manages files, and browses the web inside a secure, isolated Linux sandbox.

</td>
<td>

`antigravity-preview-09-2026`

</td>
</tr>
</tbody>
</table>

## Specialized task models {#specialized-task-models}

<table>
<thead>
<tr>
<th>

Model

</th>
<th>

Description

</th>
<th>

Endpoint

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Gemini Decision 2](/docs/models/gemini-decision-2)

</th>
<th>

Latest multimodal decision model for calibrated yes/no, choice, and score
decisions with zero output tokens using the
[Decisions API](/docs/decisions-api).

</th>
<th>

`gemini-decision-2`

</th>
</tr>
<tr>
<td>

[Gemini Decision 1](/docs/models/gemini-decision-1)

</td>
<td>

Fast, calibrated multimodal yes/no, choice, and score decisions with zero
output tokens using the [Decisions API](/docs/decisions-api).

</td>
<td>

`gemini-decision-1`

</td>
</tr>
<tr>
<td>

[Gemini Embedding 2](/docs/models/gemini-embedding-2)

</td>
<td>

Our first multimodal embedding model, mapping text, images, video, audio,
and PDFs into a unified embedding space for advanced semantic search and RAG
systems.

</td>
<td>

`gemini-embedding-2`

</td>
</tr>
<tr>
<td>

[Gemini Embedding](/docs/models/gemini-embedding-001)

</td>
<td>

High-dimensional vector representations for advanced semantic search, text
classification, and RAG systems.

</td>
<td>

`gemini-embedding-001`

</td>
</tr>
<tr>
<td>

[Gemini Robotics ER 2](/docs/robotics-overview)

</td>
<td>

Embodied reasoning model delivering advanced video understanding, spatial
reasoning, multi-step tool orchestration, and multi-robot collaboration for
robotics tasks.

</td>
<td>

`gemini-robotics-er-2-preview`

</td>
</tr>
</tbody>
</table>

## Previous models {#previous-models}

> **Warning:**
> 
>  These models are [deprecated](/docs/deprecations)
> and have been shut down. Migrate to supported models or see the
> [deprecations page](/docs/deprecations) for recommended replacements.

<table>
<thead>
<tr>
<th>

Model

</th>
<th>

Description

</th>
<th>

Endpoint

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Lyria RealTime](/docs/models/lyria-realtime-exp) (Shut down)

</th>
<th>

Experimental real-time streaming music generation model (shut down on
December 15, 2026, with no automatic rerouting).

</th>
<th>

`lyria-realtime-exp`

</th>
</tr>
<tr>
<td>

[Gemini Robotics ER 1.6](/docs/models/gemini-robotics-er-1.6-preview) (Shut down)

</td>
<td>

Advanced embodied reasoning model that understands physical spaces and plans
multi-step tasks for robotic agents with new capabilities like instrument
reading, improved spatial and physical reasoning.

</td>
<td>

`gemini-robotics-er-1.6-preview`

</td>
</tr>
<tr>
<td>

[Computer Use](/docs/models/gemini-2.5-computer-use-preview-10-2025) (Shut down)

</td>
<td>

A specialized model that can "see" a digital screen and perform UI actions
like clicking, typing, and navigating to automate complex browser tasks.

</td>
<td>

`gemini-2.5-computer-use-preview-10-2025`

</td>
</tr>
<tr>
<td>

[Gemini 2.0 Flash](/docs/models/gemini-2.0-flash) (Shut down)

</td>
<td>

Our second generation workhorse model, with next-gen features and improved
capabilities, including superior speed, native tool use, and a 1M token
context window.

</td>
<td>

`gemini-2.0-flash`

</td>
</tr>
<tr>
<td>

[Gemini 2.0 Flash-Lite](/docs/models/gemini-2.0-flash-lite) (Shut down)

</td>
<td>

Our fastest second generation model, optimized for cost efficiency and low
latency.

</td>
<td>

`gemini-2.0-flash-lite`

</td>
</tr>
<tr>
<td>

[Gemini 3.1 Flash-Lite Preview](/docs/models/gemini-3.1-flash-lite-preview)
(Shut down)

</td>
<td>

Our most cost-efficient multimodal model, offering the fastest performance
for high-frequency, lightweight tasks.

</td>
<td>

`gemini-3.1-flash-lite-preview`

</td>
</tr>
<tr>
<td>

[Gemini 3 Pro Preview](/docs/models/gemini-3-pro-preview) (Shut down)

</td>
<td>

Our state-of-the-art reasoning model, with advanced multimodal
understanding.

</td>
<td>

`gemini-3-pro-preview`

</td>
</tr>
</tbody>
</table>

## Model version name patterns {#model-versions}

Gemini models are available in either *stable*, *preview*, *latest*, or
*experimental* versions.

> Note: The following list refers to the model string
> naming convention as of September, 2025. Models released prior to that may have
> different naming conventions. Refer to the exact model string if you are using
> an older model.

### Stable {#stable .hide-from-toc}

Points to a specific stable model. Stable models usually don't change. Most
production apps should use a specific stable model.

For example: `gemini-3.6-flash`.

### Preview {#preview .hide-from-toc}

Points to a preview model which may be used for production. Preview models will
typically have billing enabled, might come with more restrictive rate limits and
will be deprecated with at least 2 weeks notice.

For example: `gemini-2.5-flash-preview-09-2025`.

### Latest {#latest .hide-from-toc}

Points to the latest release for a specific model variation. This can be a
stable, preview or experimental release. This alias will get hot-swapped with
every new release of a specific model variation. A **2-week notice** will be
provided through email before the version behind latest is changed.

For example: `gemini-flash-latest`.

### Experimental {#experimental .hide-from-toc}

Points to an experimental model which will typically not be suitable for
production use and come with more restrictive rate limits. We release
experimental models to gather feedback and get our latest updates into the hands
of developers quickly.

Experimental models are not stable and availability of model endpoints is
subject to change.

## Model deprecations {#model-deprecations}

For information about model deprecations, visit the
[Gemini deprecations](/docs/deprecations) page.


</fetched-web-content>
```

**Tool result:**

````
Fetched https://aistudio.google.com/docs/thinking from a non-preapproved source (HTTP 200 OK, text/markdown, 42189 characters).
<fetched-web-content>
> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Gemini thinking

[Gemini models](/docs/models) use a
"thinking process" that significantly improves their reasoning and multi-step
planning abilities, making them highly effective for complex tasks such as
coding, advanced mathematics, and data analysis.

When you use a thinking model, Gemini reasons internally before responding. The
Interactions API surfaces this reasoning via `thought` steps, dedicated steps
that appear chronologically alongside function calls, user inputs or model
outputs in the `steps` array.

Every thought step contains two fields:

<table>
<thead>
<tr>
<th>

Field

</th>
<th>

Required

</th>
<th>

Description

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

`signature`

</th>
<th>

✅ Yes

</th>
<th>

An encrypted representation of the model's internal reasoning state. Always present, even when the model performs minimal reasoning.

</th>
</tr>
<tr>
<td>

`summary`

</td>
<td>

❌ No

</td>
<td>

An array of content (text and/or images) summarizing the reasoning. May be empty depending on the [`thinking_summaries`](/api-reference/interactions-api) config, whether the model performed enough reasoning, or the content type (for example, image latents may not have text summaries).

</td>
</tr>
</tbody>
</table>

> **Note:**
> 
> The Interactions API handles thoughts and signatures differently than the
> `generateContent` API:
> 
> - In the `generateContent` API, there are no dedicated thought blocks. Because
>   of this, signatures are metadata that can be attached to any part, such as
>   living inside `functionCall` parts or the final part of a response.
> - In the Interactions API, thoughts are a first-class representation as
>   dedicated `thought` steps. Because of this signatures are limited exclusively
>   to two known locations, `thought` steps, or built-in tool steps (like
>   `google_search_call`/ `google_search_result`). They never appear on user
>   inputs, model outputs, or standard function calls.

## Interactions with thinking {#interactions-with-thinking}

Initiating an interaction with a thinking model is similar to any other interaction request. Specify one of the [models with thinking support](/docs/thinking#thinking-levels) in the `model` field:

Python

```python
from google import genai

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="Explain the concept of Occam's Razor and provide a simple, everyday example."
)
print(interaction.output_text)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
    model: "gemini-4-hydrogen",
    input: "Explain the concept of Occam's Razor and provide a simple, everyday example."
});
console.log(interaction.output_text);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;

Client client = new Client();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-4-hydrogen"))
        .input(
            InteractionsInput.of(
                "Explain the concept of Occam's Razor and provide a simple, everyday example."))
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

System.out.println(interaction.outputText().orElse(""));
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    res, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(interactions.CreateModelInteraction{
            Model: interactions.Model("gemini-4-hydrogen"),
            Input: interactions.NewInteractionsInput("Explain the concept of Occam's Razor and provide a simple, everyday example."),
        }),
    })
    if err != nil {
        log.Fatal(err)
    }

    if res.Interaction.OutputText != nil {
        fmt.Println(*res.Interaction.OutputText)
    }
}
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr(
        "Explain the concept of Occam's Razor and provide a simple, everyday example."),
});

Console.WriteLine(response.Interaction?.OutputText);
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Api-Revision: 2026-05-20" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": "Explain the concept of Occam'\''s Razor and provide a simple example."
  }'
```

## Thought summaries {#summaries}

Thought summaries provide insights into the model's internal reasoning process.
By default, only the final output is returned. You can enable thought summaries
with `thinking_summaries`:

Python

```python
from google import genai

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="What is the sum of the first 50 prime numbers?",
    generation_config={
        "thinking_summaries": "auto"
    }
)

for step in interaction.steps:
    if step.type == "thought":
        print("Thought summary:")
        if step.summary:
            for content_block in step.summary:
                if content_block.type == "text":
                    print(content_block.text)
        print()
    elif step.type == "model_output":
        for content_block in step.content:
            if content_block.type == "text":
                print("Answer:")
                print(content_block.text)
                print()
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
    model: "gemini-4-hydrogen",
    input: "What is the sum of the first 50 prime numbers?",
    generation_config: {
        thinking_summaries: "auto"
    }
});

for (const step of interaction.steps) {
    if (step.type === "thought") {
        console.log("Thought summary:");
        if (step.summary) {
            for (const contentBlock of step.summary) {
                if (contentBlock.type === "text") console.log(contentBlock.text);
            }
        }
    } else if (step.type === "model_output") {
        for (const contentBlock of step.content || []) {
            if (contentBlock.type === "text") {
                console.log("Answer:");
                console.log(contentBlock.text);
            }
        }
    }
}
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.Content;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.GenerationConfig;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.ModelOutputStep;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.interactions.TextContent;
import com.google.genai.gaos.models.interactions.ThinkingSummaries;
import com.google.genai.gaos.models.interactions.ThoughtStep;
import com.google.genai.gaos.models.interactions.ThoughtSummaryContent;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Collections;

Client client = new Client();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-4-hydrogen"))
        .input(InteractionsInput.of("What is the sum of the first 50 prime numbers?"))
        .generationConfig(
            GenerationConfig.builder().thinkingSummaries(ThinkingSummaries.AUTO).build())
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

for (Step step : interaction.steps().orElse(Collections.emptyList())) {
  if (step instanceof ThoughtStep thoughtStep) {
    System.out.println("Thought summary:");
    for (ThoughtSummaryContent contentBlock : thoughtStep.summary().orElse(Collections.emptyList())) {
      if (contentBlock instanceof TextContent textContent) {
        System.out.println(textContent.text().orElse(""));
      }
    }
    System.out.println();
  } else if (step instanceof ModelOutputStep outputStep) {
    for (Content contentBlock : outputStep.content().orElse(Collections.emptyList())) {
      if (contentBlock instanceof TextContent textContent) {
        System.out.println("Answer:");
        System.out.println(textContent.text().orElse(""));
        System.out.println();
      }
    }
  }
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    res, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(interactions.CreateModelInteraction{
            Model: interactions.Model("gemini-4-hydrogen"),
            Input: interactions.NewInteractionsInput("What is the sum of the first 50 prime numbers?"),
            GenerationConfig: &interactions.GenerationConfig{
                ThinkingSummaries: interactions.ThinkingSummariesAuto.ToPointer(),
            },
        }),
    })
    if err != nil {
        log.Fatal(err)
    }

    for _, step := range res.Interaction.Steps {
        if thought := step.ThoughtStep; thought != nil {
            for _, part := range thought.Summary {
                if part.TextContent != nil {
                    fmt.Printf("Thought summary:\n%s\n\n", part.TextContent.Text)
                }
            }
        }
    }

    if res.Interaction.OutputText != nil {
        fmt.Printf("Answer:\n%s\n", *res.Interaction.OutputText)
    }
}
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr("What is the sum of the first 50 prime numbers?"),
    GenerationConfig = new GenerationConfig
    {
        ThinkingSummaries = ThinkingSummaries.Auto,
    },
});

foreach (var step in response.Interaction?.Steps ?? [])
{
    if (step.ThoughtStep is { } thoughtStep)
    {
        Console.WriteLine("Thought summary:");
        foreach (var contentBlock in thoughtStep.Summary ?? [])
        {
            if (contentBlock.TextContent is { } textContent)
            {
                Console.WriteLine(textContent.Text);
            }
        }
        Console.WriteLine();
    }
    else if (step.ModelOutputStep is { } outputStep)
    {
        foreach (var contentBlock in outputStep.Content ?? [])
        {
            if (contentBlock.TextContent is { } textContent)
            {
                Console.WriteLine("Answer:");
                Console.WriteLine(textContent.Text);
                Console.WriteLine();
            }
        }
    }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Api-Revision: 2026-05-20" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": "What is the sum of the first 50 prime numbers?",
    "generation_config": {
      "thinking_summaries": "auto"
    }
  }'
```

A thought block may contain **only a signature with no summary** in these cases:

* Simple requests, where the model didn't reason enough to generate a summary
* `thinking_summaries: "none"`, where summaries are explicitly disabled
* Certain thought content types, such as images, may not have text summaries

Your code should always handle thought blocks where `summary` is empty or
absent.

## Streaming with thinking {#streaming-with-thinking}

Use streaming to receive incremental thought summaries during generation.
Thought blocks are delivered using Server-Sent Events (SSE) with two distinct
delta types:

| Delta type | Contains | When sent |
| --- | --- | --- |
| `thought_summary` | Text or image summary content | One or more deltas with incremental summary |
| `thought_signature` | The cryptographic signature | the last delta before `step.stop` |

Python

```python
from google import genai

client = genai.Client()

prompt = """
Alice, Bob, and Carol each live in a different house on the same street: red, green, and blue.
Alice does not live in the red house.
Bob does not live in the green house.
Carol does not live in the red or green house.
Which house does each person live in?
"""

thoughts = ""
answer = ""

stream = client.interactions.create(
    model="gemini-4-hydrogen",
    input=prompt,
    generation_config={
        "thinking_summaries": "auto"
    },
    stream=True
)

for event in stream:
    if event.event_type == "step.delta":
        if event.delta.type == "thought_summary":
            if not thoughts:
                print("Thinking...")
            summary_text = event.delta.content.text
            print(f"[Thought] {summary_text}", end="")
            thoughts += summary_text
        elif event.delta.type == "text" and event.delta.text:
            if not answer:
                print("\nAnswer:")
            print(event.delta.text, end="")
            answer += event.delta.text
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";

const client = new GoogleGenAI({});

const prompt = `Alice, Bob, and Carol each live in a different house on the same
street: red, green, and blue. Alice does not live in the red house.
Bob does not live in the green house.
Carol does not live in the red or green house.
Which house does each person live in?`;

let thoughts = "";
let answer = "";

const stream = await client.interactions.create({
    model: "gemini-4-hydrogen",
    input: prompt,
    generation_config: {
        thinking_summaries: "auto"
    },
    stream: true
});

for await (const event of stream) {
    if (event.event_type === "step.delta") {
        if (event.delta.type === "thought_summary") {
            if (!thoughts) console.log("Thinking...");
            if (event.delta.content?.type === "text") {
                const text = event.delta.content.text;
                process.stdout.write(`[Thought] ${text}`);
                thoughts += text;
            }
        } else if (event.delta.type === "text" && event.delta.text) {
            if (!answer) console.log("\nAnswer:");
            process.stdout.write(event.delta.text);
            answer += event.delta.text;
        }
    }
}
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.Content;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.GenerationConfig;
import com.google.genai.gaos.models.interactions.InteractionSSEEvent;
import com.google.genai.gaos.models.interactions.InteractionSSEStreamEvent;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.StepDelta;
import com.google.genai.gaos.models.interactions.StepDeltaData;
import com.google.genai.gaos.models.interactions.TextContent;
import com.google.genai.gaos.models.interactions.TextDelta;
import com.google.genai.gaos.models.interactions.ThinkingSummaries;
import com.google.genai.gaos.models.interactions.ThoughtSummaryDelta;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import com.google.genai.gaos.models.operations.CreateInteractionResponse;
import com.google.genai.gaos.utils.EventStream;

Client client = new Client();

String prompt =
    "Alice, Bob, and Carol each live in a different house on the same street: red, green, and blue.\n"
        + "Alice does not live in the red house.\n"
        + "Bob does not live in the green house.\n"
        + "Carol does not live in the red or green house.\n"
        + "Which house does each person live in?";

StringBuilder thoughts = new StringBuilder();
StringBuilder answer = new StringBuilder();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-4-hydrogen"))
        .input(InteractionsInput.of(prompt))
        .generationConfig(
            GenerationConfig.builder().thinkingSummaries(ThinkingSummaries.AUTO).build())
        .stream(true)
        .build();

CreateInteractionResponse response =
    client.interactions.create(CreateInteractionRequestBody.of(params));

try (EventStream<InteractionSSEStreamEvent> stream = response.events()) {
  for (InteractionSSEStreamEvent streamEvent : stream) {
    InteractionSSEEvent event = streamEvent.data().orElse(null);
    if (event instanceof StepDelta stepDelta) {
      StepDeltaData delta = stepDelta.delta().orElse(null);
      if (delta instanceof ThoughtSummaryDelta thoughtDelta) {
        Content content = thoughtDelta.content().orElse(null);
        if (content instanceof TextContent textContent) {
          if (thoughts.length() == 0) {
            System.out.println("Thinking...");
          }
          String summaryText = textContent.text().orElse("");
          System.out.print("[Thought] " + summaryText);
          thoughts.append(summaryText);
        }
      } else if (delta instanceof TextDelta textDelta) {
        String text = textDelta.text().orElse("");
        if (!text.isEmpty()) {
          if (answer.length() == 0) {
            System.out.println("\nAnswer:");
          }
          System.out.print(text);
          answer.append(text);
        }
      }
    }
  }
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

const prompt = `Alice, Bob, and Carol each live in a different house on the same street: red, green, and blue.
Alice does not live in the red house.
Bob does not live in the green house.
Carol does not live in the red or green house.
Which house does each person live in?`

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    res, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(interactions.CreateModelInteraction{
            Model: interactions.Model("gemini-4-hydrogen"),
            Input: interactions.NewInteractionsInput(prompt),
            GenerationConfig: &interactions.GenerationConfig{
                ThinkingSummaries: interactions.ThinkingSummariesAuto.ToPointer(),
            },
            Stream: genai.Ptr(true),
        }),
    })
    if err != nil {
        log.Fatal(err)
    }
    stream := res.InteractionSSEStreamEvent
    defer stream.Close()

    for stream.Next() {
        event := stream.Value()
        if stepDelta := event.GetDataStepDelta(); stepDelta != nil {
            if thoughtDelta := stepDelta.GetDeltaThoughtSummary(); thoughtDelta != nil {
                if textContent := thoughtDelta.GetContentText(); textContent != nil {
                    fmt.Printf("[Thought] %s", textContent.Text)
                }
            }
            if textDelta := stepDelta.GetDeltaText(); textDelta != nil {
                fmt.Print(textDelta.GetText())
            }
        }
    }
    if err := stream.Err(); err != nil {
        log.Fatal(err)
    }
}
```

C#

```csharp
using System.Text;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var prompt = """
    Alice, Bob, and Carol each live in a different house on the same street: red, green, and blue.
    Alice does not live in the red house.
    Bob does not live in the green house.
    Carol does not live in the red or green house.
    Which house does each person live in?
    """;

var thoughts = new StringBuilder();
var answer = new StringBuilder();

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr(prompt),
    GenerationConfig = new GenerationConfig
    {
        ThinkingSummaries = ThinkingSummaries.Auto,
    },
    Stream = true,
});

if (response.InteractionSSEStreamEvent != null)
{
    await foreach (var sseEvent in response.InteractionSSEStreamEvent)
    {
        if (sseEvent.GetDataStepDelta() is { } stepDelta)
        {
            if (stepDelta.GetDeltaThoughtSummary()?.GetContentText() is { } thoughtText)
            {
                if (thoughts.Length == 0)
                {
                    Console.WriteLine("Thinking...");
                }
                Console.Write($"[Thought] {thoughtText.Text}");
                thoughts.Append(thoughtText.Text);
            }
            else if (stepDelta.GetDeltaText() is { Text: { Length: > 0 } text })
            {
                if (answer.Length == 0)
                {
                    Console.WriteLine("\nAnswer:");
                }
                Console.Write(text);
                answer.Append(text);
            }
        }
    }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Api-Revision: 2026-05-20" \
  -H 'Content-Type: application/json' \
  --no-buffer \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": "Alice, Bob, and Carol each live in a different house on the same street: red, green, and blue. Alice does not live in the red house. Bob does not live in the green house. Carol does not live in the red or green house. Which house does each person live in?",
    "generation_config": {
      "thinking_summaries": "auto"
    },
    "stream": true
  }'
```

The streaming response uses Server-Sent Events (SSE) and is composed of steps
and events, for example:

```none
event: interaction.created
data: {"interaction":{"id":"v1_xxx","status":"in_progress","object":"interaction","model":"gemini-4-hydrogen"},"event_type":"interaction.created"}

event: step.start
data: {"index":0,"step":{"signature":"","summary":[{"text":"**Evaluating the clues**\n\nI'm considering...","type":"text"}],"type":"thought"},"event_type":"step.start"}

event: step.delta
data: {"index":0,"delta":{"signature":"EpoGCpcGAXLI2nx/...","type":"thought_signature"},"event_type":"step.delta"}

event: step.stop
data: {"index":0,"event_type":"step.stop"}

event: step.start
data: {"index":1,"step":{"content":[{"text":"Based on the clues provided, here","type":"text"}],"type":"model_output"},"event_type":"step.start"}

event: step.delta
data: {"index":1,"delta":{"text":" is the answer to your question...","type":"text"},"event_type":"step.delta"}

event: step.stop
data: {"index":1,"event_type":"step.stop"}

event: interaction.completed
data: {"interaction":{"id":"v1_xxx","status":"completed","usage":{"total_tokens":530,"total_input_tokens":62,"total_output_tokens":171,"total_thought_tokens":297}},"event_type":"interaction.completed"}

event: done
data: [DONE]
```

## Controlling thinking {#thinking-levels}

Gemini models engage in dynamic thinking by default, automatically adjusting
the amount of reasoning effort based on the complexity of the request. You can
control this behavior using the `thinking_level` parameter. To compare models across reasoning depth, speed, and cost, see [Choosing a model](/docs/choosing-a-model).

| Model | Default Thinking | Levels Supported |
| --- | --- | --- |
| gemini-4-carbon | On (medium) | low, medium, high |
| gemini-4-neon | On (high) | low, medium, high, xhigh |
| gemini-4-hydrogen | On (high) | low, medium, high, xhigh |
| gemini-3.8-flash | On (medium) | low, medium, high |
| gemini-3.6-flash | On (medium) | minimal, low, medium, high |
| gemini-3.5-flash-lite | On (minimal) | minimal, low, medium, high |
| gemini-3.1-pro-preview | On (high) | low, medium, high |
| gemini-3.1-flash-lite | On (minimal) | minimal, low, medium, high |
| gemini-nano-banana-3 | On (medium) | minimal, medium, high |
| gemini-nano-banana-2.1 | On (medium) | minimal, medium, high |
| gemini-3.1-flash-lite-image | On (minimal) | minimal, high |
| gemini-3-flash-preview | On (high) | minimal, low, medium, high |
| gemini-3-pro-preview | On (high) | low, high |
| gemini-2.5-flash-lite | Off | low, medium, high |
| gemini-robotics-er-2-preview | On (high) | minimal, low, medium, high |

### Understanding thinking levels {#understanding-thinking-levels}

The `thinking_level` is your main control over quality, latency, and token use in [Gemini 4 Neon](/docs/whats-new-gemini-4-neon) and [Gemini 4 Hydrogen](/docs/whats-new-gemini-4-hydrogen). Both models default to `high` and support `xhigh`:

| Thinking level | Token use | When to use |
| :--- | :--- | :--- |
| `low` | Fewest tokens, lowest latency | Cost- and latency-sensitive workloads, such as fast chat and high-throughput processing. Still capable on agentic tasks. |
| `medium` | Lower token use, faster responses | Interactive coding, live UI prototyping, responsive chat, and latency-sensitive tool calls. (Default on `gemini-4-carbon`, `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-nano-banana-3`, and `gemini-nano-banana-2.1`.) |
| `high` (default on `gemini-4-neon` and `gemini-4-hydrogen`) | Balanced intelligence and speed | Recommended default on `gemini-4-neon` and `gemini-4-hydrogen` for most tasks, including complex coding, agentic execution, tool calling, and multimodal knowledge work. Maximum reasoning depth on `gemini-4-carbon` and Gemini 3 models. |
| `xhigh` | Most tokens, deepest reasoning | Reserve for hard, multi-step coding and agentic problems where `high` falls short, when you can trade higher latency and token use (supported on `gemini-4-neon` and `gemini-4-hydrogen`). |
| `minimal` | Near-off thinking, lowest latency | Matches a near-off setting for most queries on `gemini-3.6-flash`, `gemini-3.5-flash-lite` (default), `gemini-3.1-flash-lite`, `gemini-nano-banana-3`, `gemini-nano-banana-2.1`, `gemini-3-flash-preview`, and `gemini-robotics-er-2-preview`. Not supported on Gemini 4 models or `gemini-3.8-flash`. |

Start with `high` for most complex tasks, and reserve `xhigh` for hard, multi-step problems where `high` falls short. Using `xhigh` increases latency and token use and can cause overthinking or exhaust `max_output_tokens` on simpler prompts such as text or JSON extraction. Run your evaluations at all four levels with a high `max_output_tokens` so the limit doesn't cut answers short, then pick the lowest `thinking_level` that meets your quality bar.

Python

```python
from google import genai

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="Audit this payment retry queue for race conditions and rewrite the lock acquisition logic.",
    generation_config={
        "thinking_level": "xhigh"
    }
)

print(interaction.output_text)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
  model: "gemini-4-hydrogen",
  input: "Audit this payment retry queue for race conditions and rewrite the lock acquisition logic.",
  generation_config: {
    thinking_level: "xhigh",
  },
});

console.log(interaction.output_text);
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr(
        "Audit this payment retry queue for race conditions and rewrite the lock acquisition logic."),
    GenerationConfig = new GenerationConfig
    {
        ThinkingLevel = ThinkingLevel.Xhigh,
    },
});

Console.WriteLine(response.Interaction?.OutputText);
```

REST

```bash
curl "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -X POST \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": "Audit this payment retry queue for race conditions and rewrite the lock acquisition logic.",
    "generation_config": {
      "thinking_level": "xhigh"
    }
  }'
```

The following example sets `thinking_level` to `low`:

Python

```python
from google import genai

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="Provide a list of 3 famous physicists and their key contributions",
    generation_config={
        "thinking_level": "low"
    }
)
print(interaction.output_text)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
    model: "gemini-4-hydrogen",
    input: "Provide a list of 3 famous physicists and their key contributions",
    generation_config: {
        thinking_level: "low"
    }
});
console.log(interaction.output_text);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.GenerationConfig;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.ThinkingLevel;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;

Client client = new Client();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-4-hydrogen"))
        .input(
            InteractionsInput.of(
                "Provide a list of 3 famous physicists and their key contributions"))
        .generationConfig(GenerationConfig.builder().thinkingLevel(ThinkingLevel.LOW).build())
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

System.out.println(interaction.outputText().orElse(""));
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    res, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(interactions.CreateModelInteraction{
            Model: interactions.Model("gemini-4-hydrogen"),
            Input: interactions.NewInteractionsInput("Provide a list of 3 famous physicists and their key contributions"),
            GenerationConfig: &interactions.GenerationConfig{
                ThinkingLevel: interactions.ThinkingLevelLow.ToPointer(),
            },
        }),
    })
    if err != nil {
        log.Fatal(err)
    }

    if res.Interaction.OutputText != nil {
        fmt.Println(*res.Interaction.OutputText)
    }
}
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr(
        "Provide a list of 3 famous physicists and their key contributions"),
    GenerationConfig = new GenerationConfig
    {
        ThinkingLevel = ThinkingLevel.Low,
    },
});

Console.WriteLine(response.Interaction?.OutputText);
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Api-Revision: 2026-05-20" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": "Provide a list of 3 famous physicists and their key contributions",
    "generation_config": {
      "thinking_level": "low"
    }
  }'
```

### Token limits and `max_output_tokens` {#token-limits}

The
[`max_output_tokens`](/api-reference/interactions-api/create-interaction#request-body)
generation parameter sets the maximum number of tokens a response can generate,
including thought tokens.

When set, this parameter acts as a hard cutoff enforced by the infrastructure
without changing how the model allocates its thinking budget
(`thinking_level`).

If the model hits this limit while reasoning, it stops generating with status
`"incomplete"` and returns truncated or empty output (while still billing for
any thinking tokens generated). To reduce cost or latency without truncating
responses, lower `thinking_level` (`low` or `medium`) instead of setting a
small `max_output_tokens`.

> **Note:**
> 
> [Nano Banana image generation models](/docs/image-generation) don't support
> `max_output_tokens`, so omit it from image generation requests. This parameter
> doesn't cap image tokens or billed output, and setting it can cause incomplete
> or failed requests. On supported models, adjust `thinking_level` and
> `image_size` to control latency and output tokens.

For Gemini 4 models (`gemini-4-carbon`, `gemini-4-neon`, and `gemini-4-hydrogen`), keep the following context and output limits in mind:

* **Shared 1M context window:** Input, thinking, and output tokens share a single 1M-token context window (`1,048,576` tokens). If your input tokens plus `max_output_tokens` exceed 1,048,576 tokens, the API automatically caps the output limit to the remaining space in the context window (`1,048,576` minus your input tokens).
* **Default synchronous output cap (64K):** When `background=False`, the default `max_output_tokens` cap is 65,536 tokens. A single foreground hop generates up to 65,536 tokens for streaming calls and non-streaming calls on `gemini-4-neon` and `gemini-4-hydrogen`, or up to 32,768 tokens for non-streaming calls on `gemini-4-carbon`.
* **Long decode (up to 1M tokens):** To allow Gemini 4 to reason and generate beyond `65,536` tokens (up to `1,048,576` tokens), configure `max_output_tokens` greater than `65,536` with `background=True` or client-side continuation. See [Long decode](/docs/long-decode) for details.

## Thought signatures {#signatures}

Thought signatures are encrypted representations of the model's internal
reasoning. They are required to maintain reasoning continuity across multi-turn
interactions.

The Interactions API makes handling thought signatures much simpler than the
`generateContent` API.

### Stateful mode (Recommended) {#stateful-mode-recommended}

By default, when you use the Interactions API in stateful mode (by setting
`store: true` and passing the `previous_interaction_id` in subsequent turns),
the server automatically manages the conversation state, including all thought
blocks and signatures. In this mode, you do not need to do anything regarding
signatures. They are handled entirely on the server side.

### Stateless mode {#stateless-mode}

If you are managing the conversation state yourself (stateless mode) and passing
the full history of inputs and outputs in each request:

* You **MUST** always resend all `thought` blocks exactly as they were received from the model.
* You should **NOT** remove or modify thought blocks from the history, as they contain the signatures required for the model to continue its reasoning.
* When switching models within a session, you should still resend the previous model's thought blocks. The backend manages compatibility.

> Note: Built-in tools such as Google Search can carry their own distinct
> signatures on the call/result blocks. In stateless mode, you must also resend
> these tool result signatures in subsequent turns.

## Pricing {#pricing}

When thinking is turned on, response pricing is the sum of output
tokens and thinking tokens. You can get the total number of generated thinking
tokens from the `total_thought_tokens` field.

Python

```python
print("Thoughts tokens:", interaction.usage.total_thought_tokens)
print("Output tokens:", interaction.usage.total_output_tokens)
```

JavaScript

```javascript
console.log(`Thoughts tokens: ${interaction.usage.total_thought_tokens}`);
console.log(`Output tokens: ${interaction.usage.total_output_tokens}`);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Usage;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;

Client client = new Client();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-4-hydrogen"))
        .input(InteractionsInput.of("Explain the concept of Occam's Razor."))
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.usage().isPresent()) {
  Usage usage = interaction.usage().get();
  System.out.println("Thoughts tokens: " + usage.totalThoughtTokens().orElse(0));
  System.out.println("Output tokens: " + usage.totalOutputTokens().orElse(0));
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    res, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(interactions.CreateModelInteraction{
            Model: interactions.Model("gemini-4-hydrogen"),
            Input: interactions.NewInteractionsInput("Explain the concept of Occam's Razor."),
        }),
    })
    if err != nil {
        log.Fatal(err)
    }

    if usage := res.Interaction.Usage; usage != nil {
        if usage.TotalThoughtTokens != nil {
            fmt.Println("Thoughts tokens:", *usage.TotalThoughtTokens)
        }
        if usage.TotalOutputTokens != nil {
            fmt.Println("Output tokens:", *usage.TotalOutputTokens)
        }
    }
}
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr("Explain the concept of Occam's Razor."),
});

if (response.Interaction?.Usage is { } usage)
{
    Console.WriteLine($"Thoughts tokens: {usage.TotalThoughtTokens}");
    Console.WriteLine($"Output tokens: {usage.TotalOutputTokens}");
}
```

Thinking models generate full thoughts to improve the quality of the final
response, and then output [summaries](/docs/thinking#summaries) to provide insight into the
thought process. Pricing is based on the full thought tokens the model needs to
generate, despite only the summary being output from the API.

> **Note:**
> 
> Because `max_output_tokens` applies to the combined total of thinking tokens and
> output tokens, setting a low limit can truncate responses. See
> [Token limits and `max_output_tokens`](/docs/thinking#token-limits) for details.

You can learn more about tokens in the [Token counting](/docs/tokens) guide.

## Best practices {#best-practices}

Use thinking models efficiently by following these guidelines.

- **Review reasoning**: Analyze thought summaries to understand failures and improve prompts.
- **Control thinking budget**: Prompt the model to think less for lengthy outputs to save tokens.
- **Simple tasks**: Use minimal thinking for fact retrieval or classification (e.g., "Where was DeepMind founded?").
- **Moderate tasks**: Use default thinking for comparing concepts or creative reasoning (e.g., Compare electric and hybrid cars).
- **Complex tasks**: Use maximum thinking for advanced coding, math, or multi-step planning (e.g., Solve AIME math problems).

## What's next {#whats-next}

- [Text generation](/docs/text-generation): Basic text responses
- [Function calling](/docs/function-calling): Connect to tools
- [Latest Gemini models](/docs/latest-model): Compare models and read What's new guides


</fetched-web-content>
````

**Tool result:**

```
Fetched https://openrouter.ai/docs/api-reference/chat-completion from a non-preapproved source (HTTP 200 OK, text/markdown, 235243 characters, truncated to the first 39931 from character 139931, then a model-extracted summary of the rest).
<fetched-web-content>
       additionalProperties: {}
          type: object
        replicate:
          additionalProperties: {}
          type: object
        respan:
          additionalProperties: {}
          type: object
        river:
          additionalProperties: {}
          type: object
        runway:
          additionalProperties: {}
          type: object
        sail-research:
          additionalProperties: {}
          type: object
        sakana:
          additionalProperties: {}
          type: object
        sakana-ai:
          additionalProperties: {}
          type: object
        sambanova:
          additionalProperties: {}
          type: object
        sambanova-cloaked:
          additionalProperties: {}
          type: object
        scaledown:
          additionalProperties: {}
          type: object
        seed:
          additionalProperties: {}
          type: object
        sf-compute:
          additionalProperties: {}
          type: object
        siliconflow:
          additionalProperties: {}
          type: object
        sourceful:
          additionalProperties: {}
          type: object
        speechify:
          additionalProperties: {}
          type: object
        stealth:
          additionalProperties: {}
          type: object
        stepfun:
          additionalProperties: {}
          type: object
        streamlake:
          additionalProperties: {}
          type: object
        subquadratic:
          additionalProperties: {}
          type: object
        switchpoint:
          additionalProperties: {}
          type: object
        targon:
          additionalProperties: {}
          type: object
        tencent:
          additionalProperties: {}
          type: object
        tenstorrent:
          additionalProperties: {}
          type: object
        thinkingmachines:
          additionalProperties: {}
          type: object
        tinfoil:
          additionalProperties: {}
          type: object
        together:
          additionalProperties: {}
          type: object
        together-lite:
          additionalProperties: {}
          type: object
        typesafe:
          additionalProperties: {}
          type: object
        ubicloud:
          additionalProperties: {}
          type: object
        unbiased:
          additionalProperties: {}
          type: object
        upstage:
          additionalProperties: {}
          type: object
        venice:
          additionalProperties: {}
          type: object
        voyageai:
          additionalProperties: {}
          type: object
        wafer:
          additionalProperties: {}
          type: object
        wandb:
          additionalProperties: {}
          type: object
        wandb-legacy:
          additionalProperties: {}
          type: object
        xai:
          additionalProperties: {}
          type: object
        xiaomi:
          additionalProperties: {}
          type: object
        z-ai:
          additionalProperties: {}
          type: object
      type: object
    PreferredMaxLatency:
      anyOf:
        - format: double
          type: number
        - $ref: '#/components/schemas/PercentileLatencyCutoffs'
        - type: 'null'
      description: >-
        Preferred maximum latency (in seconds). Can be a number (applies to p50)
        or an object with percentile-specific cutoffs. Endpoints above the
        threshold(s) may still be used, but are deprioritized in routing. When
        using fallback models, this may cause a fallback model to be used
        instead of the primary model if it meets the threshold.
      example: 5
    PreferredMinThroughput:
      anyOf:
        - format: double
          type: number
        - $ref: '#/components/schemas/PercentileThroughputCutoffs'
        - type: 'null'
      description: >-
        Preferred minimum throughput (in tokens per second). Can be a number
        (applies to p50) or an object with percentile-specific cutoffs.
        Endpoints below the threshold(s) may still be used, but are
        deprioritized in routing. When using fallback models, this may cause a
        fallback model to be used instead of the primary model if it meets the
        threshold.
      example: 100
    Quantization:
      enum:
        - int4
        - int8
        - fp4
        - mxfp4
        - nvfp4
        - fp6
        - fp8
        - mxfp8
        - fp16
        - bf16
        - fp32
        - unknown
      example: fp16
      type: string
    ProviderSort:
      description: The provider sorting strategy (price, throughput, latency)
      enum:
        - price
        - throughput
        - latency
        - exacto
      example: price
      type: string
    ProviderSortConfig:
      description: The provider sorting strategy (price, throughput, latency)
      example:
        by: price
        partition: model
      properties:
        by:
          description: The provider sorting strategy (price, throughput, latency)
          enum:
            - price
            - throughput
            - latency
            - exacto
            - null
          example: price
          type:
            - string
            - 'null'
        partition:
          description: >-
            Partitioning strategy for sorting: "model" (default) groups
            endpoints by model before sorting (fallback models remain
            fallbacks), "none" sorts all endpoints together regardless of model.
          enum:
            - model
            - none
            - null
          example: model
          type:
            - string
            - 'null'
      type: object
    ChatJsonSchemaConfig:
      description: JSON Schema configuration object
      example:
        description: A mathematical response
        name: math_response
        schema:
          properties:
            answer:
              type: number
          required:
            - answer
          type: object
        strict: true
      properties:
        description:
          description: Schema description for the model
          example: A mathematical response
          type: string
        name:
          description: Schema name (a-z, A-Z, 0-9, underscores, dashes, max 64 chars)
          example: math_response
          maxLength: 64
          type: string
        schema:
          additionalProperties: {}
          description: JSON Schema object
          example:
            properties:
              answer:
                type: number
            required:
              - answer
            type: object
          type: object
        strict:
          description: Enable strict schema adherence
          example: false
          type:
            - boolean
            - 'null'
      required:
        - name
      type: object
    StopServerToolsWhenCondition:
      description: A single condition that, when met, halts the server-tool agent loop.
      discriminator:
        mapping:
          finish_reason_is: '#/components/schemas/StopServerToolsWhenFinishReasonIs'
          has_tool_call: '#/components/schemas/StopServerToolsWhenHasToolCall'
          max_cost: '#/components/schemas/StopServerToolsWhenMaxCost'
          max_tokens_used: '#/components/schemas/StopServerToolsWhenMaxTokensUsed'
          step_count_is: '#/components/schemas/StopServerToolsWhenStepCountIs'
        propertyName: type
      example:
        step_count: 5
        type: step_count_is
      oneOf:
        - $ref: '#/components/schemas/StopServerToolsWhenStepCountIs'
        - $ref: '#/components/schemas/StopServerToolsWhenHasToolCall'
        - $ref: '#/components/schemas/StopServerToolsWhenMaxTokensUsed'
        - $ref: '#/components/schemas/StopServerToolsWhenMaxCost'
        - $ref: '#/components/schemas/StopServerToolsWhenFinishReasonIs'
    ChatNamedToolChoice:
      description: Named tool choice for specific function
      example:
        function:
          name: get_weather
        type: function
      properties:
        function:
          properties:
            name:
              description: Function name to call
              example: get_weather
              type: string
          required:
            - name
          type: object
        type:
          enum:
            - function
          type: string
      required:
        - type
        - function
      type: object
    ChatServerToolChoice:
      description: >-
        OpenRouter extension: force a specific server tool by naming it directly
        in `tool_choice.type` instead of wrapping it in `{ type: "function",
        function: { name } }`.
      example:
        type: openrouter:web_search
      properties:
        type:
          description: >-
            OpenRouter server-tool type to force (e.g. `openrouter:web_search`,
            `web_search`, `web_search_preview`).
          example: openrouter:web_search
          type: string
      required:
        - type
      type: object
    ChatContentCacheControl:
      allOf:
        - $ref: '#/components/schemas/AnthropicCacheControlDirective'
        - properties: {}
          type: object
      description: >-
        Anthropic-style cache breakpoint for the content part. Interchangeable
        with the OpenAI-style `prompt_cache_breakpoint` marker: OpenRouter
        converts between the two based on the provider serving the request.
      example:
        ttl: 5m
        type: ephemeral
    AdvisorServerTool_OpenRouter:
      description: >-
        OpenRouter built-in server tool: consults a higher-intelligence advisor
        model (any OpenRouter model) for guidance mid-generation and returns its
        response. Include multiple entries to offer several named advisors; at
        most one entry may omit `name` to act as the default advisor.
      example:
        parameters:
          model: ~anthropic/claude-opus-latest
          name: reviewer
        type: openrouter:advisor
      properties:
        parameters:
          $ref: '#/components/schemas/AdvisorServerToolConfig'
        type:
          enum:
            - openrouter:advisor
          type: string
      required:
        - type
      type: object
    BashServerTool:
      description: >-
        OpenRouter built-in server tool: runs shell commands server-side in a
        sandboxed container
      example:
        parameters:
          environment:
            type: container_auto
        type: openrouter:bash
      properties:
        parameters:
          $ref: '#/components/schemas/BashServerToolConfig'
        type:
          enum:
            - openrouter:bash
          type: string
      required:
        - type
      type: object
    DatetimeServerTool:
      description: 'OpenRouter built-in server tool: returns the current date and time'
      example:
        parameters:
          timezone: America/New_York
        type: openrouter:datetime
      properties:
        parameters:
          $ref: '#/components/schemas/DatetimeServerToolConfig'
        type:
          enum:
            - openrouter:datetime
          type: string
      required:
        - type
      type: object
    FilesServerTool:
      description: >-
        OpenRouter built-in server tool: read, write, edit, and list workspace
        files via the Files API. Requires an authenticated request; files come
        from the API key's workspace (or the default workspace for keys without
        one).
      example:
        parameters: {}
        type: openrouter:files
      properties:
        parameters:
          $ref: '#/components/schemas/FilesServerToolConfig'
        type:
          enum:
            - openrouter:files
          type: string
      required:
        - type
      type: object
    FusionServerTool_OpenRouter:
      description: >-
        OpenRouter built-in server tool: fans out the user prompt to a panel of
        analysis models, then asks an analyst model to summarize their
        collective output as structured JSON the outer model can synthesize
        from.
      example:
        parameters:
          analysis_models:
            - ~anthropic/claude-opus-latest
            - ~openai/gpt-sol-latest
        type: openrouter:fusion
      properties:
        parameters:
          $ref: '#/components/schemas/FusionServerToolConfig'
        type:
          enum:
            - openrouter:fusion
          type: string
      required:
        - type
      type: object
    ImageGenerationServerTool_OpenRouter:
      description: >-
        OpenRouter built-in server tool: generates images from text prompts
        using an image generation model
      example:
        parameters:
          model: openai/gpt-image-2.6-flare
          quality: high
          size: 1024x1024
        type: openrouter:image_generation
      properties:
        parameters:
          $ref: '#/components/schemas/ImageGenerationServerToolConfig'
        type:
          enum:
            - openrouter:image_generation
          type: string
      required:
        - type
      type: object
    ChatSearchModelsServerTool:
      description: >-
        OpenRouter built-in server tool: searches and filters AI models
        available on OpenRouter
      example:
        parameters:
          max_results: 5
        type: openrouter:experimental__search_models
      properties:
        parameters:
          $ref: '#/components/schemas/SearchModelsServerToolConfig'
        type:
          enum:
            - openrouter:experimental__search_models
          type: string
      required:
        - type
      type: object
    SubagentServerTool_OpenRouter:
      description: >-
        OpenRouter built-in server tool: delegates self-contained tasks to a
        smaller, cheaper, faster worker model (any OpenRouter model)
        mid-generation and returns its outcome. The worker may run as a
        sub-agent with its own tools.
      example:
        parameters:
          model: ~anthropic/claude-haiku-latest
        type: openrouter:subagent
      properties:
        parameters:
          $ref: '#/components/schemas/SubagentServerToolConfig'
        type:
          enum:
            - openrouter:subagent
          type: string
      required:
        - type
      type: object
    WebFetchServerTool:
      description: >-
        OpenRouter built-in server tool: fetches full content from a URL (web
        page or PDF)
      example:
        parameters:
          max_uses: 10
        type: openrouter:web_fetch
      properties:
        parameters:
          $ref: '#/components/schemas/WebFetchServerToolConfig'
        type:
          enum:
            - openrouter:web_fetch
          type: string
      required:
        - type
      type: object
    OpenRouterWebSearchServerTool:
      description: >-
        OpenRouter built-in server tool: searches the web for current
        information
      example:
        parameters:
          max_results: 5
        type: openrouter:web_search
      properties:
        parameters:
          $ref: '#/components/schemas/WebSearchConfig'
        type:
          enum:
            - openrouter:web_search
          type: string
      required:
        - type
      type: object
    ChatWebSearchShorthand:
      description: >-
        Web search tool using OpenAI Responses API syntax. Automatically
        converted to openrouter:web_search.
      example:
        type: web_search_preview
      properties:
        allowed_domains:
          description: >-
            Limit search results to these domains. Supported by Exa, Firecrawl,
            Parallel, Perplexity, and most native providers (Anthropic, OpenAI,
            SpaceXSI). Cannot be used with excluded_domains.
          items:
            type: string
          type: array
        engine:
          $ref: '#/components/schemas/WebSearchEngineEnum'
        exclude_domains:
          description: >-
            Alias of `excluded_domains`, matching the name the `web` plugin
            uses. Cannot be set together with `excluded_domains`.
          items:
            type: string
          type: array
        excluded_domains:
          description: >-
            Exclude search results from these domains. Supported by Exa,
            Firecrawl, Parallel, Perplexity, Anthropic, OpenAI, and SpaceXSI.
            Cannot be used with allowed_domains.
          items:
            type: string
          type: array
        include_domains:
          description: >-
            Alias of `allowed_domains`, matching the name the `web` plugin uses.
            Cannot be set together with `allowed_domains`.
          items:
            type: string
          type: array
        max_characters:
          description: >-
            Exact maximum number of characters of content per search result.
            Applies to the Exa, Parallel, and Perplexity engines; ignored with
            native provider search and Firecrawl. For Exa, caps highlight
            content per result. For Parallel, caps excerpt content per result
            (default 1,500 when omitted). For Perplexity, maps to the native
            `max_tokens_per_page` parameter (converted from characters to
            tokens) and trims the response to the exact character cap. When both
            `max_characters` and `search_context_size` are set, `max_characters`
            takes precedence. When omitted, falls back to `search_context_size`
            mapping (Exa) or engine defaults (Parallel, Perplexity).
          example: 2000
          type: integer
        max_results:
          description: >-
            Maximum number of search results to return per search call. Defaults
            to 5. Applies to Exa, Firecrawl, Parallel, and Perplexity engines;
            ignored with native provider search. Perplexity supports a maximum
            of 20; values above 20 are clamped.
          example: 5
          type: integer
        max_total_results:
          description: >-
            Maximum total number of search results across all search calls in a
            single request. Once this limit is reached, the tool will stop
            returning new results. Useful for controlling cost and context size
            in agentic loops. Defaults to 50 when not specified.
          example: 50
          type: integer
        max_uses:
          description: >-
            Maximum number of web searches the model may perform in a single
            request. Once reached, further search calls return an error result
            instead of executing. Applies to the Exa, Firecrawl, Parallel, and
            Perplexity engines. With native provider search, forwarded only to
            Anthropic (as `max_uses`); other native search providers have no
            equivalent parameter and ignore it.
          example: 3
          type: integer
        mode:
          $ref: '#/components/schemas/WebSearchMode'
        parameters:
          $ref: '#/components/schemas/WebSearchConfig'
        search_context_size:
          $ref: '#/components/schemas/SearchQualityLevel'
        type:
          enum:
            - web_search
            - web_search_preview
            - web_search_preview_2025_03_11
            - web_search_2025_08_26
          type: string
        user_location:
          $ref: '#/components/schemas/WebSearchUserLocationServerTool'
        x_search:
          $ref: '#/components/schemas/XSearchOptions'
      required:
        - type
      type: object
    ChatDynamicServerTool:
      description: >-
        Generic OpenRouter server-tool envelope. `type` names a registered
        server tool (canonical `openrouter:*` form or a registered shorthand);
        `parameters` carries tool-specific configuration validated against the
        tool definition.
      example:
        parameters: {}
        type: openrouter:datetime_v2
      properties:
        parameters:
          additionalProperties: {}
          type: object
        type:
          type: string
      required:
        - type
      type: object
    AlignmentCallRecord:
      discriminator:
        mapping:
          allowed: '#/components/schemas/AlignmentAllowedCallRecord'
          blocked: '#/components/schemas/AlignmentBlockedCallRecord'
          unavailable: '#/components/schemas/AlignmentUnavailableCallRecord'
        propertyName: outcome
      oneOf:
        - $ref: '#/components/schemas/AlignmentAllowedCallRecord'
        - $ref: '#/components/schemas/AlignmentBlockedCallRecord'
        - $ref: '#/components/schemas/AlignmentUnavailableCallRecord'
    ChatFinishReasonEnum:
      enum:
        - tool_calls
        - stop
        - length
        - content_filter
        - error
        - null
      example: stop
      type:
        - string
        - 'null'
    ChatTokenLogprobs:
      description: Log probabilities for the completion
      example:
        content:
          - bytes: null
            logprob: -0.612345
            token: ' Hello'
            top_logprobs: []
        refusal: null
      properties:
        content:
          description: Log probabilities for content tokens
          items:
            $ref: '#/components/schemas/ChatTokenLogprob'
          type:
            - array
            - 'null'
        refusal:
          description: Log probabilities for refusal tokens
          items:
            $ref: '#/components/schemas/ChatTokenLogprob'
          type:
            - array
            - 'null'
      required:
        - content
      type:
        - object
        - 'null'
    RouterAttempt:
      example:
        model: openai/gpt-4o
        provider: OpenAI
        status: 200
      properties:
        model:
          type: string
        provider:
          type: string
        status:
          type: integer
      required:
        - provider
        - model
        - status
      type: object
    EndpointsMetadata:
      example:
        available:
          - model: openai/gpt-4o
            provider: OpenAI
            selected: true
        total: 3
      properties:
        available:
          items:
            $ref: '#/components/schemas/EndpointInfo'
          type: array
        total:
          type: integer
      required:
        - total
        - available
      type: object
    RouterParams:
      additionalProperties: {}
      example:
        version_group: anthropic/claude-sonnet-4
      properties:
        quality_floor:
          format: double
          type: number
        throughput_floor:
          format: double
          type: number
        version_group:
          type: string
      type: object
    PipelineStage:
      example:
        data:
          action: redacted
          engines:
            - presidio
          flagged: true
          matched_entity_types:
            - EMAIL
            - PHONE
        name: content-filter
        summary: PII redacted via Presidio (EMAIL, PHONE)
        type: guardrail
      properties:
        cost_usd:
          format: double
          type:
            - number
            - 'null'
        data:
          additionalProperties: {}
          type: object
        guardrail_id:
          type: string
        guardrail_scope:
          type: string
        name:
          type: string
        summary:
          type: string
        type:
          $ref: '#/components/schemas/PipelineStageType'
      required:
        - type
        - name
      type: object
    RoutingStrategy:
      enum:
        - direct
        - auto
        - free
        - latest
        - alias
        - fallback
        - pareto
        - bodybuilder
        - fusion
      example: direct
      type: string
    CostDetails:
      description: Breakdown of upstream inference costs
      example:
        upstream_inference_completions_cost: 0.0004
        upstream_inference_cost: null
        upstream_inference_prompt_cost: 0.0008
        upstream_inference_request_cost: 0.0005
      properties:
        server_tool_cost:
          description: >-
            Metered server-tool execution cost (for example, shell sandbox time)
            billed for this request, in USD. Matches the billed checkpoint and
            settlement amounts exactly. 0 when a metered server tool ran but
            settled at zero dollars; absent when no metered server tool ran.
          format: double
          type:
            - number
            - 'null'
        upstream_inference_completions_cost:
          format: double
          type: number
        upstream_inference_cost:
          format: double
          type:
            - number
            - 'null'
        upstream_inference_prompt_cost:
          format: double
          type: number
        upstream_inference_request_cost:
          description: >-
            Flat per-request fee charged by the endpoint for this request, in
            USD. Absent when the endpoint has no per-request fee.
          format: double
          type: number
      required:
        - upstream_inference_prompt_cost
        - upstream_inference_completions_cost
      type:
        - object
        - 'null'
    DeferredToolsDetails:
      description: >-
        Totals across every upstream model call of a deferred-tools run. The
        native usage fields report only the final call; cost covers every call.
      example:
        completion_tokens: 180
        prompt_tokens: 2400
        total_tokens: 2580
        turns: 2
      properties:
        completion_tokens:
          description: Completion tokens summed over every upstream call
          type: integer
        prompt_tokens:
          description: Prompt tokens summed over every upstream call
          type: integer
        total_tokens:
          description: Sum of the above two fields
          type: integer
        turns:
          description: Upstream model calls the run made
          exclusiveMinimum: 0
          type: integer
      required:
        - turns
        - prompt_tokens
        - completion_tokens
        - total_tokens
      type: object
    ServerToolUseDetails:
      description: Usage for server-side tool execution (e.g., web search)
      example:
        tool_calls_executed: 2
        tool_calls_requested: 2
        web_search_requests: 2
      properties:
        tool_calls_executed:
          description: >-
            Number of OpenRouter server tool calls that executed and produced a
            result.
          type:
            - integer
            - 'null'
        tool_calls_requested:
          description: >-
            Total number of OpenRouter server-orchestrated tool calls the model
            requested, across all tool types. Provider-native tools (e.g. native
            web search) are not counted here.
          type:
            - integer
            - 'null'
        web_search_requests:
          description: >-
            Number of billed web searches run by server-side tools. A
            server-orchestrated search call that did not run (for example,
            refused by max_uses or the key spend limit) or that failed is not
            counted, so this can be lower than tool_calls_requested. For
            server-orchestrated tool calls a web search is also counted in
            tool_calls_requested; provider-native web search may report
            web_search_requests only. Do not sum the two.
          type:
            - integer
            - 'null'
      type:
        - object
        - 'null'
    ChatStreamChoice:
      description: Streaming completion choice chunk
      example:
        delta:
          content: Hello
          role: assistant
        finish_reason: null
        index: 0
      properties:
        delta:
          $ref: '#/components/schemas/ChatStreamDelta'
        finish_reason:
          $ref: '#/components/schemas/ChatFinishReasonEnum'
        index:
          description: Choice index
          example: 0
          type: integer
        logprobs:
          $ref: '#/components/schemas/ChatTokenLogprobs'
      required:
        - delta
        - finish_reason
        - index
      type: object
    ApiErrorType:
      description: Canonical OpenRouter error type, stable across all API formats
      enum:
        - context_length_exceeded
        - max_tokens_exceeded
        - token_limit_exceeded
        - string_too_long
        - authentication
        - permission_denied
        - payment_required
        - rate_limit_exceeded
        - provider_overloaded
        - provider_unavailable
        - invalid_request
        - invalid_prompt
        - not_found
        - precondition_failed
        - payload_too_large
        - unprocessable
        - content_policy_violation
        - refusal
        - invalid_image
        - image_too_large
        - image_too_small
        - unsupported_image_format
        - image_not_found
        - image_download_failed
        - server
        - timeout
        - unmapped
      example: rate_limit_exceeded
      type: string
    DeferredBm25Search:
      description: Deterministic BM25 retrieval over supplied tool definitions.
      example:
        max_results: 5
        type: bm25
      properties:
        max_results:
          type: integer
        miss_sources:
          description: >-
            Universal profile only, for searches the router answers through the
            `tool_search` wrapper. Unless false, a search that matches nothing
            also names the deferred sources this search covers (namespaces, MCP
            servers, and shared `<server>_` prefixes; up to 40 names or 2,000
            characters, with a count of any omitted) and tells the model that a
            source the search does not cover is unreachable through it in this
            request, so it can make a client tool call the task already needs
            (or a read-only one) and search again on a later turn instead of
            concluding the integration is missing. A hit gets the same guidance
            after its matches when, as a heuristic on the model's own words, the
            query's leading word has 3 to 64 characters, no query word names a
            searchable source, and the leading word is not among the words of
            the deferred tools' names (the union of every deferred tool name's
            tokens, whole and split as the search index splits names; a
            camel-case word counts when each of its parts is), with descriptions
            left out so a tool that merely mentions another product cannot mask
            it (`jira create issue` answered with another tracker's issue
            tools). Direct tools, including a client's built-in tools, are
            already in the tool list and are not named. False: a miss suggests
            other keywords and the closest names only.
          type: boolean
        siblings:
          description: >-
            Universal profile only, for searches the router answers through the
            `tool_search` wrapper; code-mode `search()` and a client-owned tool
            search list the matched tools alone. When true, each result also
            names up to 16 other deferred tools of every source a match came
            from, so a model that found one tool of an MCP server learns its
            neighbours without another search. Absent or false: results list the
            matched tools alone.
          type: boolean
        spread:
          description: >-
            Universal profile only, for keyword searches the router answers
            through the `tool_search` wrapper. When true, a result spreads
            across sources: of the 3 x limit best-scoring candidates, those
            scoring at least 60% of the best match take at most 2 slots per
            source (MCP server, namespace or shared `<server>_` prefix; a tool
            with no source is never capped), and the remaining slots fill in
            score order, so a catalog with several systems for one job (web
            search, page extraction) shows one of each instead of the top
            system's siblings. Absent or false: results are the best matches in
            score order.
          type: boolean
        type:
          enum:
            - bm25
          type: string
      required:
        - type
      type: object
    DeferredCustomSearch:
      description: >-
        Caller-executed search returning existing tool identities under
        result_key.
      example:
        max_results: 5
        result_key: tool_names
        tool_id: search_catalog
        type: custom
      properties:
        max_results:
          type: integer
        result_key:
          minLength: 1
          type: string
        tool_id:
          minLength: 1
          type: string
        type:
          enum:
            - custom
          type: string
      required:
        - type
        - tool_id
        - result_key
      type: object
    DeferredRegexSearch:
      description: Versioned safe-regex retrieval over supplied tool definitions.
      example:
        max_results: 5
        type: regex
      properties:
        max_results:
          type: integer
        miss_sources:
          description: >-
            Universal profile only, for searches the router answers through the
            `tool_search` wrapper. Unless false, a search that matches nothing
            also names the deferred sources this search covers (namespaces, MCP
            servers, and shared `<server>_` prefixes; up to 40 names or 2,000
            characters, with a count of any omitted) and tells the model that a
            source the search does not cover is unreachable through it in this
            request, so it can make a client tool call the task already needs
            (or a read-only one) and search again on a later turn instead of
            concluding the integration is missing. A hit gets the same guidance
            after its matches when, as a heuristic on the model's own words, the
            query's leading word has 3 to 64 characters, no query word names a
            searchable source, and the leading word is not among the words of
            the deferred tools' names (the union of every deferred tool name's
            tokens, whole and split as the search index splits names; a
            camel-case word counts when each of its parts is), with descriptions
            left out so a tool that merely mentions another product cannot mask
            it (`jira create issue` answered with another tracker's issue
            tools). Direct tools, including a client's built-in tools, are
            already in the tool list and are not named. False: a miss suggests
            other keywords and the closest names only.
          type: boolean
        siblings:
          description: >-
            Universal profile only, for searches the router answers through the
            `tool_search` wrapper; code-mode `search()` and a client-owned tool
            search list the matched tools alone. When true, each result also
            names up to 16 other deferred tools of every source a match came
            from, so a model that found one tool of an MCP server learns its
            neighbours without another search. Absent or false: results list the
            matched tools alone.
          type: boolean
        type:
          enum:
            - regex
          type: string
      required:
        - type
      type: object
    ChatAudioOutput:
      description: Audio output data or reference
      example:
        data: UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1f
        expires_at: 1677652400
        id: audio_abc123
        transcript: Hello! How can I help you today?
      properties:
        data:
          description: Base64 encoded audio data
          type: string
        expires_at:
          description: Audio expiration timestamp
          type: integer
        id:
          description: Audio output identifier
          type: string
        transcript:
          description: Audio transcript
          type: string
      type: object
    ChatContentItems:
      description: Content part for chat completion messages
      discriminator:
        mapping:
          file: '#/components/schemas/ChatContentFile'
          image_url: '#/components/schemas/ChatContentImage'
          input_audio: '#/components/schemas/ChatContentAudio'
          input_video: '#/components/schemas/Legacy_ChatContentVideo'
          text: '#/components/schemas/ChatContentText'
          video_url: '#/components/schemas/ChatContentVideo'
        propertyName: type
      example:
        text: Hello, world!
        type: text
      oneOf:
        - $ref: '#/components/schemas/ChatContentText'
        - $ref: '#/components/schemas/ChatContentImage'
        - $ref: '#/components/schemas/ChatContentAudio'
        - $ref: '#/components/schemas/Legacy_ChatContentVideo'
        - $ref: '#/components/schemas/ChatContentVideo'
        - $ref: '#/components/schemas/ChatContentFile'
    ChatAssistantImages:
      description: Generated images from image generation models
      example:
        - image_url:
            url: data:image/png;base64,iVBORw0KGgo...
      items:
        properties:
          image_url:
            properties:
              url:
                description: URL or base64-encoded data of the generated image
                type: string
            required:
              - url
            type: object
        required:
          - image_url
        type: object
      type: array
    ChatReasoningDetails:
      description: Reasoning details for extended thinking models
      example:
        - text: Let me work through this step by step...
          type: reasoning.text
      items:
        $ref: '#/components/schemas/ReasoningDetailUnion'
      type: array
    ChatToolCall:
      description: Tool call made by the assistant
      example:
        function:
          arguments: '{"location": "Boston, MA"}'
          name: get_current_weather
        id: call_abc123
        type: function
      properties:
        function:
          properties:
            arguments:
              description: Function arguments as JSON string
              type: string
            name:
              description: Function name to call
              type: string
          required:
            - name
            - arguments
          type: object
        id:
          description: Tool call identifier
          type: string
        type:
          enum:
            - function
          type: string
      required:
        - id
        - type
        - function
      type: object
    ConfigurationUpdate:
      additionalProperties: false
      description: >-
        Mid-conversation configuration update. Changes reasoning effort from
        this point onward without invalidating the prompt cache for the
        preceding turns.
      example:
        reasoning:
          effort: low
      properties:
        reasoning:
          $ref: '#/components/schemas/ConfigurationUpdateReasoning'
      required:
        - reasoning
      type: object
    ChatContentText:
      description: Text content part
      example:
        text: Hello, world!
        type: text
      properties:
        cache_control:
          $ref: '#/components/schemas/ChatContentCacheControl'
        prompt_cache_breakpoint:
          $ref: '#/components/schemas/PromptCacheBreakpoint'
        text:
          type: string
        type:
          enum:
            - text
          type: string
      required:
        - type
        - text
      type: object
    ArmorAutoMode:
      properties:
        allow:
          items:
            anyOf:
              - maxLength: 8122
                minLength: 1
                type: string
              - $ref: '#/components/schemas/ArmorRule'
          type: array
        environment:
   

[The verbatim page text stops here, 179862 of 235243 characters in; re-fetching this URL returns the same split. What follows is a model-extracted summary, for your request, of the remaining 55381 characters.]
The excerpt doesn't include the schemas you asked for. It contains none of `ChatChoice`, `ChatUsage`, `ChatToolChoice`, `ChatMessages`/assistant or tool message schemas, or any `ErrorData` or in-stream error definition. I can't report their field names, enum values, or error shapes from this content.

The excerpt does include some related schemas:

- **`ChatStreamDelta`** (streaming message delta) has these properties: `audio`, `content`, `reasoning`, `reasoning_details`, `refusal`, `role`, and `tool_calls`. `role` is an enum with the single value `assistant`.
- **`ChatStreamToolCall`** (streaming tool call delta) has `function` (with `arguments` and `name`), `id`, `index` (required), and `type`, which is an enum with the single value `function`.
- **`ChatStreamReasoningDetails`** is an array of `ReasoningDetailUnion`. That union is discriminated by `type` and has four variants: `reasoning.encrypted`, `reasoning.server_tool_call`, `reasoning.summary`, and `reasoning.text`.
- **`ChatTokenLogprob`** has `bytes`, `logprob`, `token`, and `top_logprobs`.
- **`StopServerToolsWhenFinishReasonIs`** describes a stop condition: "Stop when the upstream model emits this finish reason (e.g. `length`)." This is a server-tool config, not the `ChatChoice` `finish_reason` enum.

The excerpt does not mention `cached_tokens`, `reasoning_tokens`, or `cost`. To get the schemas you need, provide the sections that define `ChatChoice`, `ChatUsage`, `ChatToolChoice`, the message schemas, and `ErrorData`.
</fetched-web-content>
```

**Tool result:**

````
Fetched https://aistudio.google.com/docs/function-calling from a non-preapproved source (HTTP 200 OK, text/markdown, 160304 characters, truncated to the first 39938, then a model-extracted summary of the rest; the final 20366 characters were not read — to read on, call WebFetch again with the same url and offset: 139938).
<fetched-web-content>
> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Function calling with the Gemini API

Function calling lets you connect models to external tools and APIs.
Instead of generating text responses, the model determines when to call specific
functions and provides the necessary parameters to execute real-world actions.
This allows the model to act as a bridge between natural language and real-world
actions and data. Function calling has 3 primary use cases:

- [**Take Actions:**](/docs/function-calling#meeting) Interact with external systems using APIs, such as
  scheduling appointments, creating invoices, sending emails, or controlling
  smart home devices.
- [**Augment Knowledge:**](/docs/function-calling#weather) Access information from external sources like
  databases, APIs, and knowledge bases.
- [**Extend Capabilities:**](/docs/function-calling#chart) Use external tools to perform computations and
  extend the limitations of the model, such as using a calculator or creating
  charts.

You can browse examples of these use cases below:

### Schedule Meeting {#meeting}

This example shows how to define a function that schedules a meeting with attendees at a specific time, allowing the model to parse user requests and return structured arguments to trigger actions in external systems.

Python

```python
from google import genai

schedule_meeting_function = {
    "type": "function",
    "name": "schedule_meeting",
    "description": "Schedules a meeting with specified attendees at a given time and date.",
    "parameters": {
        "type": "object",
        "properties": {
            "attendees": {"type": "array", "items": {"type": "string"}},
            "date": {"type": "string", "description": "Date (e.g., '2024-07-29')"},
            "time": {"type": "string", "description": "Time (e.g., '15:00')"},
            "topic": {"type": "string", "description": "The meeting topic."},
        },
        "required": ["attendees", "date", "time", "topic"],
    },
}

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="Schedule a meeting with Bob and Alice for 03/14/2025 at 10:00 AM about Q3 planning.",
    tools=[{"type": "function", **schedule_meeting_function}],
)

for step in interaction.steps:
    if step.type == "function_call":
        print(f"Function to call: {step.name}")
        print(f"Arguments: {step.arguments}")
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
  model: 'gemini-4-hydrogen',
  input: 'Schedule a meeting with Bob and Alice for 03/27/2025 at 10:00 AM about Q3 planning.',
  tools: [
    {
      type: "function",
      name: "schedule_meeting",
      description: "Schedule a meeting with specified attendees, date, time, and topic.",
      parameters: {
        type: "object",
        properties: {
          attendees: {
            type: "array",
            items: { type: "string" },
            description: "List of attendee names or email addresses",
          },
          date: { type: "string", description: "Date of the meeting (YYYY-MM-DD)" },
          time: { type: "string", description: "Time of the meeting (HH:MM)" },
          topic: { type: "string", description: "Subject or topic of the meeting" },
        },
        required: ["attendees", "date", "time", "topic"],
      },
    },
  ],
});

for (const step of interaction.steps) {
  if (step.type === 'function_call') {
    console.log(`Function to call: ${step.name}`);
    console.log(`Arguments: ${JSON.stringify(step.arguments)}`);
  }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": "Schedule a meeting with Bob and Alice for 03/27/2025 at 10:00 AM about Q3 planning.",
    "tools": [{
        "type": "function",
        "name": "schedule_meeting",
        "description": "Schedules a meeting with specified attendees at a given time and date.",
        "parameters": {
          "type": "object",
          "properties": {
            "attendees": {"type": "array", "items": {"type": "string"}},
            "date": {"type": "string"},
            "time": {"type": "string"},
            "topic": {"type": "string"}
          },
          "required": ["attendees", "date", "time", "topic"]
        }
    }]
  }'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();

Map<String, Object> attendeesProp = new HashMap<>();
attendeesProp.put("type", "array");
Map<String, Object> itemsMap = new HashMap<>(); itemsMap.put("type", "string"); attendeesProp.put("items", itemsMap);

Map<String, Object> dateProp = new HashMap<>();
dateProp.put("type", "string");
dateProp.put("description", "Date (e.g., \"2024-07-29\")");

Map<String, Object> timeProp = new HashMap<>();
timeProp.put("type", "string");
timeProp.put("description", "Time (e.g., \"15:00\")");

Map<String, Object> topicProp = new HashMap<>();
topicProp.put("type", "string");
topicProp.put("description", "The meeting topic.");

Map<String, Object> properties = new HashMap<>();
properties.put("attendees", attendeesProp);
properties.put("date", dateProp);
properties.put("time", timeProp);
properties.put("topic", topicProp);

Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");
parameters.put("properties", properties);
parameters.put("required", Arrays.asList("attendees", "date", "time", "topic"));

Function scheduleMeetingFunction =
    Function.builder()
        .name("schedule_meeting")
        .description("Schedules a meeting with specified attendees at a given time and date.")
        .parameters(parameters)
        .build();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-3.6-flash"))
        .input(InteractionsInput.of("Schedule a meeting with Bob and Alice for 03/27/2025 at 10:00 AM about Q3 planning."))
        .tools(Arrays.asList(scheduleMeetingFunction))
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep functionCall = (FunctionCallStep) step;
      System.out.println("Function to call: " + functionCall.name().orElse(""));
      System.out.println("Arguments: " + functionCall.arguments().orElse(null));
    }
  }
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    scheduleMeetingFunction := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("schedule_meeting"),
        Description: genai.Ptr("Schedules a meeting with specified attendees at a given time and date."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "attendees": map[string]any{
                    "type":  "array",
                    "items": map[string]any{"type": "string"},
                },
                "date": map[string]any{
                    "type":        "string",
                    "description": "Date (e.g., '2024-07-29')",
                },
                "time": map[string]any{
                    "type":        "string",
                    "description": "Time (e.g., '15:00')",
                },
                "topic": map[string]any{
                    "type":        "string",
                    "description": "The meeting topic.",
                },
            },
            "required": []string{"attendees", "date", "time", "topic"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-4-hydrogen"),
                Input: interactions.NewInteractionsInput("Schedule a meeting with Bob and Alice for 03/14/2025 at 10:00 AM about Q3 planning."),
                Tools: []interactions.Tool{scheduleMeetingFunction},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fc := step.FunctionCallStep
            fmt.Println("Function to call:", fc.Name)
            fmt.Println("Arguments:", fc.Arguments)
        }
    }
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var scheduleMeetingFunction = new Function
{
    Name = "schedule_meeting",
    Description = "Schedules a meeting with specified attendees at a given time and date.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["attendees"] = new Dictionary<string, object>
            {
                ["type"] = "array",
                ["items"] = new Dictionary<string, object> { ["type"] = "string" },
            },
            ["date"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "Date (e.g., '2024-07-29')",
            },
            ["time"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "Time (e.g., '15:00')",
            },
            ["topic"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "The meeting topic.",
            },
        },
        ["required"] = new List<string> { "attendees", "date", "time", "topic" },
    },
};

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr(
        "Schedule a meeting with Bob and Alice for 03/14/2025 at 10:00 AM about Q3 planning."),
    Tools = new List<Tool> { Tool.CreateFunction(scheduleMeetingFunction) },
});

foreach (var step in response.Interaction?.Steps ?? [])
{
    if (step.FunctionCallStep is { } fc)
    {
        Console.WriteLine($"Function to call: {fc.Name}");
        Console.WriteLine($"Arguments: {JsonSerializer.Serialize(fc.Arguments)}");
    }
}
```

### Get Weather {#weather}

This example shows how to define a function that retrieves temperature data for a location, enabling the model to call external APIs to answer queries requiring real-time or external information.

Python

```python
from google import genai

weather_function = {
    "type": "function",
    "name": "get_current_temperature",
    "description": "Gets the current temperature for a given location.",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {
                "type": "string",
                "description": "The city name, e.g. San Francisco",
            },
        },
        "required": ["location"],
    },
}

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="What's the temperature in London?",
    tools=[weather_function],
)

for step in interaction.steps:
    if step.type == "function_call":
        print(f"Function to call: {step.name}")
        print(f"Arguments: {step.arguments}")
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
  model: 'gemini-4-hydrogen',
  input: "What's the temperature in London?",
  tools: [
    {
      type: "function",
      name: "get_current_weather",
      description: "Get the current weather for a given location",
      parameters: {
        type: "object",
        properties: {
          location: { type: "string", description: "City and state, e.g. San Francisco, CA" },
          unit: { type: "string", enum: ["celsius", "fahrenheit"] },
        },
        required: ["location"],
      },
    },
  ],
});

for (const step of interaction.steps) {
  if (step.type === 'function_call') {
    console.log(`Function to call: ${step.name}`);
    console.log(`Arguments: ${JSON.stringify(step.arguments)}`);
  }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": "What'\''s the temperature in London?",
    "tools": [{
      "type": "function",
      "name": "get_current_temperature",
      "description": "Gets the current temperature for a given location.",
      "parameters": {
        "type": "object",
        "properties": {
          "location": {"type": "string", "description": "The city name"}
        },
        "required": ["location"]
      }
    }]
  }'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();

Map<String, Object> locationProp = new HashMap<>();
locationProp.put("type", "string");
locationProp.put("description", "The city name, e.g. San Francisco");

Map<String, Object> properties = new HashMap<>();
properties.put("location", locationProp);

Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");
parameters.put("properties", properties);
parameters.put("required", Arrays.asList("location"));

Function weatherFunction =
    Function.builder()
        .name("get_current_temperature")
        .description("Gets the current temperature for a given location.")
        .parameters(parameters)
        .build();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-3.6-flash"))
        .input(InteractionsInput.of("What's the temperature in London?"))
        .tools(Arrays.asList(weatherFunction))
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep functionCall = (FunctionCallStep) step;
      System.out.println("Function to call: " + functionCall.name().orElse(""));
      System.out.println("Arguments: " + functionCall.arguments().orElse(null));
    }
  }
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    weatherFunction := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("get_current_temperature"),
        Description: genai.Ptr("Gets the current temperature for a given location."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "location": map[string]any{
                    "type":        "string",
                    "description": "The city name, e.g. San Francisco",
                },
            },
            "required": []string{"location"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-4-hydrogen"),
                Input: interactions.NewInteractionsInput("What's the temperature in London?"),
                Tools: []interactions.Tool{weatherFunction},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fc := step.FunctionCallStep
            fmt.Println("Function to call:", fc.Name)
            fmt.Println("Arguments:", fc.Arguments)
        }
    }
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var weatherFunction = new Function
{
    Name = "get_current_temperature",
    Description = "Gets the current temperature for a given location.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["location"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "The city name, e.g. San Francisco",
            },
        },
        ["required"] = new List<string> { "location" },
    },
};

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr("What's the temperature in London?"),
    Tools = new List<Tool> { Tool.CreateFunction(weatherFunction) },
});

foreach (var step in response.Interaction?.Steps ?? [])
{
    if (step.FunctionCallStep is { } fc)
    {
        Console.WriteLine($"Function to call: {fc.Name}");
        Console.WriteLine($"Arguments: {JsonSerializer.Serialize(fc.Arguments)}");
    }
}
```

### Create Chart {#chart}

This example shows how to define a function that generates a bar chart from structured data, demonstrating how the model can use external tools to perform computations or create visual assets:

Python

```python
from google import genai

create_chart_function = {
    "type": "function",
    "name": "create_bar_chart",
    "description": "Creates a bar chart given a title, labels, and values.",
    "parameters": {
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "The title for the chart."},
            "labels": {"type": "array", "items": {"type": "string"}},
            "values": {"type": "array", "items": {"type": "number"}},
        },
        "required": ["title", "labels", "values"],
    },
}

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="Create a bar chart titled 'Quarterly Sales' with Q1: 50000, Q2: 75000, Q3: 60000.",
    tools=[create_chart_function],
)

for step in interaction.steps:
    if step.type == "function_call":
        print(f"Function to call: {step.name}")
        print(f"Arguments: {step.arguments}")
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
  model: 'gemini-4-hydrogen',
  input: "Create a bar chart titled 'Quarterly Sales' with Q1: 50000, Q2: 75000, Q3: 60000.",
  tools: [
    {
      type: "function",
      name: "create_chart",
      description: "Create a chart based on provided data",
      parameters: {
        type: "object",
        properties: {
          chart_type: { type: "string", enum: ["bar", "line", "pie"] },
          data: { type: "string", description: "JSON string of chart data points" },
          title: { type: "string", description: "Title of the chart" },
        },
        required: ["chart_type", "data", "title"],
      },
    },
  ],
});

for (const step of interaction.steps) {
  if (step.type === 'function_call') {
    console.log(`${step.name}(${JSON.stringify(step.arguments)})`);
  }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": "Create a bar chart titled '\''Quarterly Sales'\'' with Q1: 50000, Q2: 75000, Q3: 60000.",
    "tools": [{
        "type": "function",
        "name": "create_bar_chart",
        "description": "Creates a bar chart given a title, labels, and values.",
        "parameters": {
          "type": "object",
          "properties": {
            "title": {"type": "string"},
            "labels": {"type": "array", "items": {"type": "string"}},
            "values": {"type": "array", "items": {"type": "number"}}
          },
          "required": ["title", "labels", "values"]
        }
    }]
  }'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();

Map<String, Object> properties = new HashMap<>();
Map<String, Object> titleMap = new HashMap<>(); titleMap.put("type", "string"); titleMap.put("description", "The title for the chart."); properties.put("title", titleMap);
Map<String, Object> labelsMap = new HashMap<>(); labelsMap.put("type", "array"); labelsMap.put("items", Collections.singletonMap("type", "string")); properties.put("labels", labelsMap);
Map<String, Object> valuesMap = new HashMap<>(); valuesMap.put("type", "array"); valuesMap.put("items", Collections.singletonMap("type", "number")); properties.put("values", valuesMap);

Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");
parameters.put("properties", properties);
parameters.put("required", Arrays.asList("title", "labels", "values"));

Function createChartFunction =
    Function.builder()
        .name("create_bar_chart")
        .description("Creates a bar chart given a title, labels, and values.")
        .parameters(parameters)
        .build();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-3.6-flash"))
        .input(InteractionsInput.of("Create a bar chart titled 'Quarterly Sales' with Q1: 50000, Q2: 75000, Q3: 60000."))
        .tools(Arrays.asList(createChartFunction))
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep functionCall = (FunctionCallStep) step;
      System.out.println(functionCall.name().orElse("") + "(" + functionCall.arguments().orElse(null) + ")");
    }
  }
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    createChartFunction := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("create_bar_chart"),
        Description: genai.Ptr("Creates a bar chart given a title, labels, and values."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "title": map[string]any{
                    "type":        "string",
                    "description": "The title for the chart.",
                },
                "labels": map[string]any{
                    "type":  "array",
                    "items": map[string]any{"type": "string"},
                },
                "values": map[string]any{
                    "type":  "array",
                    "items": map[string]any{"type": "number"},
                },
            },
            "required": []string{"title", "labels", "values"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-4-hydrogen"),
                Input: interactions.NewInteractionsInput("Create a bar chart titled 'Quarterly Sales' with Q1: 50000, Q2: 75000, Q3: 60000."),
                Tools: []interactions.Tool{createChartFunction},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fc := step.FunctionCallStep
            fmt.Println("Function to call:", fc.Name)
            fmt.Println("Arguments:", fc.Arguments)
        }
    }
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var createChartFunction = new Function
{
    Name = "create_bar_chart",
    Description = "Creates a bar chart given a title, labels, and values.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["title"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "The title for the chart.",
            },
            ["labels"] = new Dictionary<string, object>
            {
                ["type"] = "array",
                ["items"] = new Dictionary<string, object> { ["type"] = "string" },
            },
            ["values"] = new Dictionary<string, object>
            {
                ["type"] = "array",
                ["items"] = new Dictionary<string, object> { ["type"] = "number" },
            },
        },
        ["required"] = new List<string> { "title", "labels", "values" },
    },
};

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr(
        "Create a bar chart titled 'Quarterly Sales' with Q1: 50000, Q2: 75000, Q3: 60000."),
    Tools = new List<Tool> { Tool.CreateFunction(createChartFunction) },
});

foreach (var step in response.Interaction?.Steps ?? [])
{
    if (step.FunctionCallStep is { } fc)
    {
        Console.WriteLine($"Function to call: {fc.Name}");
        Console.WriteLine($"Arguments: {JsonSerializer.Serialize(fc.Arguments)}");
    }
}
```

## How function calling works {#how-it-works}

![](https://www.gstatic.com/cloud-cms/6fae8435a773b720d5db0c8746efb318.png)

Function calling involves a structured interaction between your application, the
model, and external functions:

1. **Define Function Declaration:** Define the function's name, parameters, and
   purpose to the model.
2. **Call LLM with function declarations:** Send user prompt along with the
   function declaration(s) to the model.
3. **Execute Function Code (Your Responsibility):** The model *doesn't*
   execute the function itself. Extract the name and args and execute in
   your application.
4. **Create User friendly response:** Send the result back to the model for a
   final, user-friendly response.

This process can be repeated over multiple turns. The model supports calling
multiple functions in a single turn ([parallel function calling](/docs/function-calling#parallel_function_calling)) and in sequence ([compositional function calling](/docs/function-calling#compositional_function_calling)).

### Step 1: Define a function declaration {#step-1}

Python

```python
set_light_values_declaration = {
    "type": "function",
    "name": "set_light_values",
    "description": "Sets the brightness and color temperature of a light.",
    "parameters": {
        "type": "object",
        "properties": {
            "brightness": {
                "type": "integer",
                "description": "Light level from 0 to 100",
            },
            "color_temp": {
                "type": "string",
                "enum": ["daylight", "cool", "warm"],
                "description": "Color temperature",
            },
        },
        "required": ["brightness", "color_temp"],
    },
}

def set_light_values(brightness: int, color_temp: str) -> dict:
    """Set the brightness and color temperature of a room light."""
    return {"brightness": brightness, "colorTemperature": color_temp}
```

JavaScript

```javascript
const setLightValuesTool = {
  type: 'function',
  name: 'set_light_values',
  description: 'Sets the brightness and color temperature of a light.',
  parameters: {
    type: 'object',
    properties: {
      brightness: { type: 'number', description: 'Light level from 0 to 100' },
      color_temp: { type: 'string', enum: ['daylight', 'cool', 'warm'] },
    },
    required: ['brightness', 'color_temp'],
  },
};

function setLightValues(brightness = 0, color_temp = 'daylight') {
  return { brightness: brightness, colorTemperature: color_temp };
}
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
    }
  }
}
```

Go

```go
package main

import (
    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
)

func setLightValues(brightness int, colorTemp string) map[string]any {
    return map[string]any{
        "brightness":       brightness,
        "colorTemperature": colorTemp,
    }
}

func main() {
    setLightValuesDeclaration := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("set_light_values"),
        Description: genai.Ptr("Sets the brightness and color temperature of a light."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "brightness": map[string]any{
                    "type":        "integer",
                    "description": "Light level from 0 to 100",
                },
                "color_temp": map[string]any{
                    "type":        "string",
                    "enum":        []string{"daylight", "cool", "warm"},
                    "description": "Color temperature",
                },
            },
            "required": []string{"brightness", "color_temp"},
        },
    })
    _ = setLightValuesDeclaration
}
```

C#

```csharp
using Google.GenAI.Interactions.Models.Interactions;

var setLightValuesDeclaration = Tool.CreateFunction(new Function
{
    Name = "set_light_values",
    Description = "Sets the brightness and color temperature of a light.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["brightness"] = new Dictionary<string, object>
            {
                ["type"] = "integer",
                ["description"] = "Light level from 0 to 100",
            },
            ["color_temp"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["enum"] = new List<string> { "daylight", "cool", "warm" },
                ["description"] = "Color temperature",
            },
        },
        ["required"] = new List<string> { "brightness", "color_temp" },
    },
});

static Dictionary<string, object> SetLightValues(int brightness, string colorTemp) =>
    new() { ["brightness"] = brightness, ["colorTemperature"] = colorTemp };
```

### Step 2: Call the model with function declarations {#step-2}

Python

```python
from google import genai

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="Turn the lights down to a romantic level",
    tools=[set_light_values_declaration],
)

fc_step = next(s for s in interaction.steps if s.type == "function_call")
print(fc_step)
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
  model: 'gemini-4-hydrogen',
  input: 'Turn the lights down to a romantic level',
  tools: [
    {
      type: "function",
      name: "set_light_values",
      description: "Set the brightness and color temperature of a room light.",
      parameters: {
        type: "object",
        properties: {
          brightness: { type: "number", description: "Light level from 0 to 100." },
          color_temp: { type: "string", description: "Color temperature (e.g. daylight, cool_white, warm_white)." },
        },
        required: ["brightness", "color_temp"],
      },
    },
  ],
});

let fcStep;
for (const step of interaction.steps || []) {
  if (step.type === 'function_call') {
    fcStep = step;
    break;
  }
}
console.log(fcStep);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
    }
  }
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    setLightValuesDeclaration := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("set_light_values"),
        Description: genai.Ptr("Sets the brightness and color temperature of a light."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "brightness": map[string]any{
                    "type":        "integer",
                    "description": "Light level from 0 to 100",
                },
                "color_temp": map[string]any{
                    "type":        "string",
                    "enum":        []string{"daylight", "cool", "warm"},
                    "description": "Color temperature",
                },
            },
            "required": []string{"brightness", "color_temp"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-4-hydrogen"),
                Input: interactions.NewInteractionsInput("Turn the lights down to a romantic level"),
                Tools: []interactions.Tool{setLightValuesDeclaration},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    var fcStep *interactions.FunctionCallStep
    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fcStep = step.FunctionCallStep
            break
        }
    }
    fmt.Println(fcStep)
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

va

[The verbatim page text stops here, 39938 of 160304 characters in; re-fetching this URL at the same offset returns the same split. What follows is a model-extracted summary, for your request, of the remaining 120366 characters (its final 20366 characters were not read at all).]
The page doesn't contain the REST details you asked about. Its REST examples use the Interactions API (`/v1beta/interactions`), not a `functionDeclarations`/`toolConfig` format, so I can't confirm those field names. Here is what the page shows.

**Tool schema:** Each function is a tool object with `"type": "function"`, plus `"name"`, `"description"`, and `"parameters"`. The page doesn't mention `parametersJsonSchema`. Inside `parameters`, it shows `"type": "object"`, `"properties"`, and `"required"`. Property fields include `"type"` and `"description"`, and one example uses `"enum"`. It doesn't mention `additionalProperties` or other JSON Schema keywords.

**Function-calling modes:** The page lists four `tool_choice` values, set under `generation_config`: `auto` (the default), `any`, `none`, and `validated`. It also shows an `allowed_tools` object with `"mode"` and `"tools"`. It doesn't mention `functionCallingConfig`.

**Returned function calls:** The model returns a step with `"type": "function_call"`, plus `id`, `name`, and `arguments`. The page shows `arguments` as an object, not an `args` field.

**Sending results back:** You send a step with `"type": "function_result"`, `"name"`, `"call_id"`, and `"result"`. The `result` field is an array of content blocks, such as `{"type": "text", "text": ...}`. The page doesn't use `functionResponse` or a `role` value.

**Thought signatures:** The page says that "Gemini 3 series models use an internal 'thinking' process that improves function calling," and that "The SDKs automatically handle thought signatures for you." For stateless use, it says to send model-generated steps back exactly as received. For tool retrieval, it says to send `tool_search_call` and `tool_search_result` steps back unchanged, including their `signature` field, or the next request fails with a `400` error.
</fetched-web-content>
````

**Tool result:**

```
Fetched https://aistudio.google.com/api-reference/generate-content from a non-preapproved source (HTTP 200 OK, text/markdown, 90193 characters, truncated to the first 39929, then a model-extracted summary of the rest).
<fetched-web-content>
> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Generating content

The Gemini API supports content generation with images, audio, code, tools, and more. For details on each of these features, read on and check out the task-focused sample code, or read the comprehensive guides.

*  [Text generation](/docs/text-generation)
*  [Vision](/docs/image-understanding)
*  [Audio](/docs/audio)
*  [Embeddings](/docs/embeddings)
*  [Long context](/docs/long-context)
*  [Code execution](/docs/code-execution)
*  [JSON Mode](/docs/structured-output)
*  [Function calling](/docs/function-calling)
*  [System instructions](/docs/text-generation#system-instructions)

## Methods {#methods}

<table>
<thead>
<tr>
<th>

Method

</th>
<th>

HTTP request

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Generating content](/api-reference/generate-content/generate-content)

</th>
<th>

`POST` `/v1beta/models/{model}:generateContent`

Generates a model response given an input [`GenerateContentRequest`](/api-reference/generate-content/generate-content#request-body).

</th>
</tr>
<tr>
<td>

[Streaming generated content](/api-reference/generate-content/stream-generate-content)

</td>
<td>

`POST` `/v1beta/models/{model}:streamGenerateContent`

Generates a [streamed response](/docs/text-generation#streaming-responses) from the model given an input [`GenerateContentRequest`](/api-reference/generate-content/stream-generate-content#request-body).

</td>
</tr>
<tr>
<td>

[Creating an ephemeral auth token](/api-reference/generate-content/create-token)

</td>
<td>

`POST` `/v1beta/auth_tokens`

Creates a token that can be used to constrain the behavior of a BidiGenerateContent session.

</td>
</tr>
</tbody>
</table>

## Data Models {#data-models}

### GenerateContentResponse {#Resource:GenerateContentResponse}

Response from the model supporting multiple candidate responses.

Safety ratings and content filtering are reported for both
prompt in `GenerateContentResponse.prompt_feedback` and for each candidate
in `finish_reason` and in `safety_ratings`. The API:

-  Returns either all requested candidates or none of them

-  Returns no candidates at all only if there was something wrong with the
   prompt (check `prompt_feedback`)

-  Reports feedback on each candidate in `finish_reason` and
   `safety_ratings`.


**Properties:**

**candidates**: [`Candidate`](/api-reference/generate-content#Resource:Candidate) `array`

Candidate responses from the model.

**promptFeedback**: `PromptFeedback`

Returns the prompt's feedback related to the content filters.

**blockReason**: `string enum`

Optional. If set, the prompt was blocked and no candidates are returned. Rephrase the prompt.

Possible values:

- `BLOCK_REASON_UNSPECIFIED`: Default value. This value is unused.
- `SAFETY`: Prompt was blocked due to safety reasons. Inspect `safety_ratings` to understand which safety category blocked it.
- `OTHER`: Prompt was blocked due to unknown reasons.
- `BLOCKLIST`: Prompt was blocked due to the terms which are included from the terminology blocklist.
- `PROHIBITED_CONTENT`: Prompt was blocked due to prohibited content.
- `IMAGE_SAFETY`: Candidates blocked due to unsafe image generation content.

**safetyRatings**: [`SafetyRating`](/api-reference/generate-content#Resource:SafetyRating) `array`

Ratings for safety of the prompt. There is at most one rating per category.

**usageMetadata**: `UsageMetadata`

Output only. Metadata on the generation requests' token usage.

**promptTokenCount**: `integer`

Number of tokens in the prompt. When `cached_content` is set, this is still the total effective prompt size meaning this includes the number of tokens in the cached content.

**cachedContentTokenCount**: `integer`

Number of tokens in the cached part of the prompt (the cached content)

**candidatesTokenCount**: `integer`

Total number of tokens across all the generated response candidates.

**toolUsePromptTokenCount**: `integer`

Output only. Number of tokens present in tool-use prompt(s).

**thoughtsTokenCount**: `integer`

Output only. Number of tokens of thoughts for thinking models.

**totalTokenCount**: `integer`

Total token count for the generation request (prompt + tool-use prompt + thoughts + response candidates).

**promptTokensDetails**: [`ModalityTokenCount`](/api-reference/generate-content#Resource:ModalityTokenCount) `array`

Output only. List of modalities that were processed in the request input.

**cacheTokensDetails**: [`ModalityTokenCount`](/api-reference/generate-content#Resource:ModalityTokenCount) `array`

Output only. List of modalities of the cached content in the request input.

**candidatesTokensDetails**: [`ModalityTokenCount`](/api-reference/generate-content#Resource:ModalityTokenCount) `array`

Output only. List of modalities that were returned in the response.

**toolUsePromptTokensDetails**: [`ModalityTokenCount`](/api-reference/generate-content#Resource:ModalityTokenCount) `array`

Output only. List of modalities that were processed for tool-use request inputs.

**serviceTier**: [`ServiceTier`](/api-reference/generate-content#Resource:ServiceTier)

Output only. Service tier of the request.

Possible values:

- `unspecified`: Default service tier, which is standard.
- `standard`: Standard service tier.
- `flex`: Flex service tier.
- `priority`: Priority service tier.

**modelVersion**: `string`

Output only. The model version used to generate the response.

**responseId**: `string`

Output only. response_id is used to identify each response.

**modelStatus**: `ModelStatus`

Output only. The current model status of this model.

**modelStage**: `ModelStage`

The stage of the underlying model.

Possible values:

- `MODEL_STAGE_UNSPECIFIED`: Unspecified model stage.
- `EXPERIMENTAL`: Models in this stage are for experimental purposes only.
- `PREVIEW`: Models in this stage are more mature than experimental models.
- `STABLE`: Models in this stage are considered stable and ready for production use.
- `LEGACY`: If the model is on this stage, it means that this model is on the path to deprecation in near future. Only existing customers can use this model.
- `RETIRED`: Models in this stage are retired. These models cannot be used.

**retirementTime**: `string`

The time at which the model will be retired.

**message**: `string`

A message explaining the model status.

### Candidate {#Resource:Candidate}

A response candidate generated from the model.

**Properties:**

**index**: `integer`

Output only. Index of the candidate in the list of response candidates.

**content**: [`Content`](/api-reference/generate-content#Resource:Content)

Output only. Generated content returned from the model.

**finishReason**: `string enum`

Optional. Output only. The reason why the model stopped generating tokens. If empty, the model has not stopped generating tokens.

Possible values:

- `FINISH_REASON_UNSPECIFIED`: Default value. This value is unused.
- `STOP`: Natural stop point of the model or provided stop sequence.
- `MAX_TOKENS`: The maximum number of tokens as specified in the request was reached.
- `SAFETY`: The response candidate content was flagged for safety reasons.
- `RECITATION`: The response candidate content was flagged for recitation reasons.
- `LANGUAGE`: The response candidate content was flagged for using an unsupported language.
- `OTHER`: Unknown reason.
- `BLOCKLIST`: Token generation stopped because the content contains forbidden terms.
- `PROHIBITED_CONTENT`: Token generation stopped for potentially containing prohibited content.
- `SPII`: Token generation stopped because the content potentially contains Sensitive Personally Identifiable Information (SPII).
- `MALFORMED_FUNCTION_CALL`: The function call generated by the model is invalid.
- `IMAGE_SAFETY`: Token generation stopped because generated images contain safety violations.
- `IMAGE_PROHIBITED_CONTENT`: Image generation stopped because generated images has other prohibited content.
- `IMAGE_OTHER`: Image generation stopped because of other miscellaneous issue.
- `NO_IMAGE`: The model was expected to generate an image, but none was generated.
- `IMAGE_RECITATION`: Image generation stopped due to recitation.
- `UNEXPECTED_TOOL_CALL`: Model generated a tool call but no tools were enabled in the request.
- `TOO_MANY_TOOL_CALLS`: Model called too many tools consecutively, thus the system exited execution.
- `MISSING_THOUGHT_SIGNATURE`: Request has at least one thought signature missing.
- `MALFORMED_RESPONSE`: Finished due to malformed response.
- `ESCALATION`: Request was filtered by an escalation rule.
- `PUP_LIMITED_DISABLED`: Indicates that token generation stopped because the user account is limited or disabled due to Prohibited Use Policy (PUP) violations.
- `CONTINUATION`: Token generation was stopped because the response reached the per-request token limit, but generation is not yet complete. The model response can be continued via a subsequent request using the returned `continuation_token`. Note, the `max_output_tokens` is cumulative across continuation hops and must be monotonically increased or omitted.

**finishMessage**: `string`

Optional. Output only. Details the reason why the model stopped generating tokens. This is populated only when `finish_reason` is set.

**safetyRatings**: [`SafetyRating`](/api-reference/generate-content#Resource:SafetyRating) `array`

List of ratings for the safety of a response candidate. There is at most one rating per category.

**citationMetadata**: [`CitationMetadata`](/api-reference/generate-content#Resource:CitationMetadata)

Output only. Citation information for model-generated candidate. This field may be populated with recitation information for any text included in the `content`. These are passages that are "recited" from copyrighted material in the foundational LLM's training data.

**tokenCount**: `integer`

Output only. Token count for this candidate.

**groundingAttributions**: `GroundingAttribution array`

Output only. Attribution information for sources that contributed to a grounded answer. This field is populated for `GenerateAnswer` calls.

**sourceId**: `AttributionSourceId`

Output only. Identifier for the source contributing to this attribution.

**source**: `Union type`

Union field `source` can be only one of the following:

**groundingPassage**: `GroundingPassageId`

Identifier for an inline passage.

**passageId**: `string`

Output only. ID of the passage matching the `GenerateAnswerRequest`'s `GroundingPassage.id`.

**partIndex**: `integer`

Output only. Index of the part within the `GenerateAnswerRequest`'s `GroundingPassage.content`.

**semanticRetrieverChunk**: `SemanticRetrieverChunk`

Identifier for a `Chunk` fetched via Semantic Retriever.

**source**: `string`

Output only. Name of the source matching the request's `SemanticRetrieverConfig.source`. Example: `corpora/123` or `corpora/123/documents/abc`

**chunk**: `string`

Output only. Name of the `Chunk` containing the attributed text. Example: `corpora/123/documents/abc/chunks/xyz`

**content**: [`Content`](/api-reference/generate-content#Resource:Content)

Grounding source content that makes up this attribution.

**groundingMetadata**: `GroundingMetadata`

Output only. Grounding metadata for the candidate. This field is populated for `GenerateContent` calls.

**searchEntryPoint**: `SearchEntryPoint`

Optional. Google search entry for the following-up web searches.

**renderedContent**: `string`

Optional. Web content snippet that can be embedded in a web page or an app webview.

**sdkBlob**: `string`

Optional. Base64 encoded JSON representing array of tuple.

**groundingChunks**: `GroundingChunk array`

List of supporting references retrieved from specified grounding source. When streaming, this only contains the grounding chunks that have not been included in the grounding metadata of previous responses.

**chunkType**: `Union type`

Chunk type.

Union field `chunkType` can be only one of the following:

**web**: `Web`

Grounding chunk from the web.

**uri**: `string`

Output only. URI reference of the chunk.

**title**: `string`

Output only. Title of the chunk.

**image**: `Image`

Optional. Grounding chunk from image search.

**sourceUri**: `string`

The web page URI for attribution.

**imageUri**: `string`

The image asset URL.

**title**: `string`

The title of the web page that the image is from.

**domain**: `string`

The root domain of the web page that the image is from, e.g. "example.com".

**retrievedContext**: `RetrievedContext`

Optional. Grounding chunk from context retrieved by the file search tool.

**uri**: `string`

Optional. URI reference of the semantic retrieval document.

**title**: `string`

Optional. Title of the document.

**text**: `string`

Optional. Text of the chunk.

**fileSearchStore**: `string`

Optional. Name of the `FileSearchStore` containing the document. Example: `fileSearchStores/123`

**customMetadata**: `GroundingChunkCustomMetadata array`

Optional. User-provided metadata about the retrieved context.

**value**: `Union type`

The value of the metadata. Can be a string, a list of strings, or a number.

Union field `value` can be only one of the following:

**stringValue**: `string`

Optional. The string value of the metadata.

**stringListValue**: `GroundingChunkStringList`

Optional. A list of string values for the metadata.

**values**: `string array`

The string values of the list.

**numericValue**: `number`

Optional. The numeric value of the metadata. The expected range for this value depends on the specific `key` used.

**key**: `string`

The key of the metadata.

**pageNumber**: `integer`

Optional. Page number of the retrieved context, if applicable.

**mediaId**: `string`

Optional. The media blob resource name for multimodal file search results. Format: fileSearchStores/{file_search_store_id}/media/{blob_id}

**maps**: `Maps`

Optional. Grounding chunk from Google Maps.

**uri**: `string`

URI reference of the place.

**title**: `string`

Title of the place.

**text**: `string`

Text description of the place answer.

**placeId**: `string`

The ID of the place, in `places/{place_id}` format. A user can use this ID to look up that place.

**placeAnswerSources**: `PlaceAnswerSources`

Sources that provide answers about the features of a given place in Google Maps.

**reviewSnippets**: `ReviewSnippet array`

Snippets of reviews that are used to generate answers about the features of a given place in Google Maps.

**reviewId**: `string`

The ID of the review snippet.

**googleMapsUri**: `string`

A link that corresponds to the user review on Google Maps.

**title**: `string`

Title of the review.

**groundingSupports**: `GoogleAiGenerativelanguageV1betaGroundingSupport array`

List of grounding support.

**segment**: `GoogleAiGenerativelanguageV1betaSegment`

Segment of the content this support belongs to.

**partIndex**: `integer`

The index of a Part object within its parent Content object.

**startIndex**: `integer`

Start index in the given Part, measured in bytes. Offset from the start of the Part, inclusive, starting at zero.

**endIndex**: `integer`

End index in the given Part, measured in bytes. Offset from the start of the Part, exclusive, starting at zero.

**text**: `string`

The text corresponding to the segment from the response.

**groundingChunkIndices**: `integer array`

Optional. A list of indices (into 'grounding_chunk' in `response.candidate.grounding_metadata`) specifying the citations associated with the claim. For instance [1,3,4] means that grounding_chunk[1], grounding_chunk[3], grounding_chunk[4] are the retrieved content attributed to the claim. If the response is streaming, the grounding_chunk_indices refer to the indices across all responses. It is the client's responsibility to accumulate the grounding chunks from all responses (while maintaining the same order).

**confidenceScores**: `number array`

Optional. Confidence score of the support references. Ranges from 0 to 1. 1 is the most confident. This list must have the same size as the grounding_chunk_indices.

**renderedParts**: `integer array`

Output only. Indices into the `parts` field of the candidate's content. These indices specify which rendered parts are associated with this support source.

**retrievalMetadata**: `RetrievalMetadata`

Metadata related to retrieval in the grounding flow.

**googleSearchDynamicRetrievalScore**: `number`

Optional. Score indicating how likely information from google search could help answer the prompt. The score is in the range [0, 1], where 0 is the least likely and 1 is the most likely. This score is only populated when google search grounding and dynamic retrieval is enabled. It will be compared to the threshold to determine whether to trigger google search.

**webSearchQueries**: `string array`

Web search queries for the following-up web search.

**imageSearchQueries**: `string array`

Image search queries used for grounding.

**googleMapsWidgetContextToken**: `string`

Optional. Resource name of the Google Maps widget context token that can be used with the PlacesContextElement widget in order to render contextual data. Only populated in the case that grounding with Google Maps is enabled.

**avgLogprobs**: `number`

Output only. Average log probability score of the candidate.

**logprobsResult**: `LogprobsResult`

Output only. Log-likelihood scores for the response tokens and top tokens

**logProbabilitySum**: `number`

Sum of log probabilities for all tokens.

**topCandidates**: `TopCandidates array`

Length = total number of decoding steps.

**candidates**: `LogprobsResultCandidate array`

Sorted by log probability in descending order.

**token**: `string`

The candidate’s token string value.

**tokenId**: `integer`

The candidate’s token id value.

**logProbability**: `number`

The candidate's log probability.

**chosenCandidates**: `LogprobsResultCandidate array`

Length = total number of decoding steps. The chosen candidates may or may not be in top_candidates.

**token**: `string`

The candidate’s token string value.

**tokenId**: `integer`

The candidate’s token id value.

**logProbability**: `number`

The candidate's log probability.

**urlContextMetadata**: `UrlContextMetadata`

Output only. Metadata related to url context retrieval tool.

**urlMetadata**: `UrlMetadata array`

List of url context.

**retrievedUrl**: `string`

Retrieved url by the tool.

**urlRetrievalStatus**: `string enum`

Status of the url retrieval.

Possible values:

- `URL_RETRIEVAL_STATUS_UNSPECIFIED`: Default value. This value is unused.
- `URL_RETRIEVAL_STATUS_SUCCESS`: Url retrieval is successful.
- `URL_RETRIEVAL_STATUS_ERROR`: Url retrieval is failed due to error.
- `URL_RETRIEVAL_STATUS_PAYWALL`: Url retrieval is failed because the content is behind paywall.
- `URL_RETRIEVAL_STATUS_UNSAFE`: Url retrieval is failed because the content is unsafe.

**continuationToken**: `string`

An optional opaque continuation token returned when `finish_reason` is `CONTINUATION`. Clients can pass this token in a subsequent `GenerateContentRequest` to continue generation.

### CitationMetadata {#Resource:CitationMetadata}

A collection of source attributions for a piece of content.

**Properties:**

**citationSources**: `CitationSource array`

Citations to sources for a specific response.

**startIndex**: `integer`

Optional. Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**endIndex**: `integer`

Optional. End of the attributed segment, exclusive.

**uri**: `string`

Optional. URI that is attributed as a source for a portion of the text.

**license**: `string`

Optional. License for the GitHub project that is attributed as a source for segment. License info is required for code citations.

### HarmCategory {#Resource:HarmCategory}

**Possible values:**

- `HARM_CATEGORY_UNSPECIFIED`: Category is unspecified.
- `HARM_CATEGORY_HARASSMENT`: **Gemini** - Harassment content.
- `HARM_CATEGORY_HATE_SPEECH`: **Gemini** - Hate speech and content.
- `HARM_CATEGORY_SEXUALLY_EXPLICIT`: **Gemini** - Sexually explicit content.
- `HARM_CATEGORY_DANGEROUS_CONTENT`: **Gemini** - Dangerous content.
- `HARM_CATEGORY_JAILBREAK`: **Gemini** - Prompts attempting to bypass or subvert the model's safety guidelines (jailbreak attempts).

### ModalityTokenCount {#Resource:ModalityTokenCount}

Represents token counting info for a single modality.

**Properties:**

**modality**: `GenerativeLanguageModality`

The modality associated with this token count.

Possible values:

- `MODALITY_UNSPECIFIED`: Unspecified modality.
- `TEXT`: Plain text.
- `IMAGE`: Image.
- `VIDEO`: Video.
- `AUDIO`: Audio.
- `DOCUMENT`: Document, e.g. PDF.

**tokenCount**: `integer`

Number of tokens.

### SafetyRating {#Resource:SafetyRating}

Safety rating for a piece of content.

The safety rating contains the category of harm and the
harm probability level in that category for a piece of content.
Content is classified for safety across a number of
harm categories and the probability of the harm classification is included
here.

**Properties:**

**category**: required [`HarmCategory`](/api-reference/generate-content#Resource:HarmCategory)

The category for this rating.

Possible values:

- `HARM_CATEGORY_UNSPECIFIED`: Category is unspecified.
- `HARM_CATEGORY_HARASSMENT`: **Gemini** - Harassment content.
- `HARM_CATEGORY_HATE_SPEECH`: **Gemini** - Hate speech and content.
- `HARM_CATEGORY_SEXUALLY_EXPLICIT`: **Gemini** - Sexually explicit content.
- `HARM_CATEGORY_DANGEROUS_CONTENT`: **Gemini** - Dangerous content.
- `HARM_CATEGORY_JAILBREAK`: **Gemini** - Prompts attempting to bypass or subvert the model's safety guidelines (jailbreak attempts).

**probability**: required `string enum`

The probability of harm for this content.

Possible values:

- `HARM_PROBABILITY_UNSPECIFIED`: Probability is unspecified.
- `NEGLIGIBLE`: Content has a negligible chance of being unsafe.
- `LOW`: Content has a low chance of being unsafe.
- `MEDIUM`: Content has a medium chance of being unsafe.
- `HIGH`: Content has a high chance of being unsafe.

**blocked**: `boolean`

Was this content blocked because of this rating?

### SafetySetting {#Resource:SafetySetting}

Safety setting, affecting the safety-blocking behavior.

Passing a safety setting for a category changes the allowed probability that
content is blocked.

**Properties:**

**category**: required [`HarmCategory`](/api-reference/generate-content#Resource:HarmCategory)

The category for this setting.

Possible values:

- `HARM_CATEGORY_UNSPECIFIED`: Category is unspecified.
- `HARM_CATEGORY_HARASSMENT`: **Gemini** - Harassment content.
- `HARM_CATEGORY_HATE_SPEECH`: **Gemini** - Hate speech and content.
- `HARM_CATEGORY_SEXUALLY_EXPLICIT`: **Gemini** - Sexually explicit content.
- `HARM_CATEGORY_DANGEROUS_CONTENT`: **Gemini** - Dangerous content.
- `HARM_CATEGORY_JAILBREAK`: **Gemini** - Prompts attempting to bypass or subvert the model's safety guidelines (jailbreak attempts).

**threshold**: required `string enum`

Controls the probability threshold at which harm is blocked.

Possible values:

- `HARM_BLOCK_THRESHOLD_UNSPECIFIED`: Threshold is unspecified.
- `BLOCK_LOW_AND_ABOVE`: Content with NEGLIGIBLE will be allowed.
- `BLOCK_MEDIUM_AND_ABOVE`: Content with NEGLIGIBLE and LOW will be allowed.
- `BLOCK_ONLY_HIGH`: Content with NEGLIGIBLE, LOW, and MEDIUM will be allowed.
- `BLOCK_NONE`: All content will be allowed.
- `OFF`: Turn off the safety filter.

### ServiceTier {#Resource:ServiceTier}

**Possible values:**

- `unspecified`: Default service tier, which is standard.
- `standard`: Standard service tier.
- `flex`: Flex service tier.
- `priority`: Priority service tier.

### Content {#Resource:Content}

The base structured datatype containing multi-part content of a message.

A [`Content`](/api-reference/generate-content#Resource:Content) includes a `role` field designating the producer of the [`Content`](/api-reference/generate-content#Resource:Content)
and a `parts` field containing multi-part data that contains the content of
the message turn.

**Properties:**

**parts**: `Part array`

Ordered `Parts` that constitute a single message. Parts may have different MIME types.

**data**: `Union type`

Union field `data` can be only one of the following:

**text**: `string`

Inline text.

**inlineData**: `Blob`

Inline media bytes.

**mimeType**: `string`

The IANA standard MIME type of the source data. Examples of supported types:

- Images: image/png, image/jpeg, image/jpg, image/webp, image/heic, image/heif, image/gif, image/avif
- Audio: audio/*, video/audio/s16le, video/audio/wav
- Video: video/*
- Text: text/plain, text/html, text/css, text/javascript, text/x-typescript, text/csv, text/markdown, text/x-python, text/xml, text/rtf, video/text/timestamp
- Applications: application/x-javascript, application/x-typescript, application/x-python-code, application/json, application/x-ipynb+json, application/rtf, application/pdf For additional context, see [Supported file formats](/docs/file-input-methods#supported-content-types).

**data**: `string`

Raw bytes for media formats.

**displayName**: `string`

Optional. Specifies the name used to refer to this blob to the model (e.g. "my_blob.png"). Used as the blob reference identifier when `verbalization_mode` is set to `REFERENCE_ONLY`.

**functionCall**: `FunctionCall`

A predicted `FunctionCall` returned from the model that contains a string representing the `FunctionDeclaration.name` with the arguments and their values.

**name**: required `string`

The name of the function to call. Must be a-z, A-Z, 0-9, or contain underscores and dashes, with a maximum length of 128.

**id**: `string`

Optional. Unique identifier of the function call. If populated, the client to execute the `function_call` and return the response with the matching `id`.

**args**: `object`

Optional. The function parameters and values in JSON object format.

**functionResponse**: `FunctionResponse`

The result output of a `FunctionCall` that contains a string representing the `FunctionDeclaration.name` and a structured JSON object containing any output from the function is used as context to the model.

**name**: required `string`

The name of the function to call. Must be a-z, A-Z, 0-9, or contain underscores and dashes, with a maximum length of 128.

**response**: required `object`

The function response in JSON object format. Callers can use any keys of their choice that fit the function's syntax to return the function output, e.g. "output", "result", etc. In particular, if the function call failed to execute, the response can have an "error" key to return error details to the model. Multimedia can be included by using a subobject containing a single "$ref" key whose value is the `inline_data.display_name` or `file_data.display_name` of a `FunctionResponsePart` holding the multimedia. See [Multimodal function responses](/docs/function-calling#multimodal).

**id**: `string`

Optional. The identifier of the function call this response is for. Populated by the client to match the corresponding function call `id`.

**parts**: `FunctionResponsePart array`

Optional. Ordered `Parts` that constitute a function response. Parts may have different IANA MIME types.

**data**: `Union type`

The data of the function response part.

Union field `data` can be only one of the following:

**inlineData**: `FunctionResponseBlob`

Inline media bytes.

**mimeType**: `string`

The IANA standard MIME type of the source data. Examples:

- image/png
- image/jpeg

If an unsupported MIME type is provided, an error will be returned. For a complete list of supported types, see [Supported file formats](/docs/file-input-methods#supported-content-types).

**data**: `string`

Raw bytes for media formats.

**displayName**: `string`

Optional. Display name of the blob. Used to provide a label or filename to distinguish blobs, and to reference the blob from `FunctionResponse.response` (for example, via `{"$ref": "DISPLAY_NAME"}`).

**fileData**: `FunctionResponseFileData`

URI based data.

**fileUri**: required `string`

URI.

**mimeType**: `string`

The IANA standard MIME type of the source data. If an unsupported MIME type is provided, an error will be returned. For a complete list of supported types, see [Multimodal function responses](/docs/function-calling#multimodal) and [Supported file formats](/docs/file-input-methods#supported-content-types).

**displayName**: `string`

Optional. Display name of the file. Used to provide a label or filename to distinguish file data, and to reference the file from `FunctionResponse.response` (for example, via `{"$ref": "DISPLAY_NAME"}`).

**metadata**: `Union type`

Controls extra preprocessing of data. Set this when `inline_data` or `file_data` is present to configure per-part static media preprocessing.

Union field `metadata` can be only one of the following:

**videoMetadata**: `VideoMetadata`

Optional. Video metadata. The metadata should only be specified while the video data is presented in inline_data or file_data.

**startOffset**: `string`

Optional. The start offset of the video.

**endOffset**: `string`

Optional. The end offset of the video.

**fps**: `number`

Optional. The frame rate of the video sent to the model. If not specified, the default value will be 1.0. The fps range is (0.0, 24.0].

**contentLayers**: `string enum array`

Optional. Content layers to return. If empty, defaults to [FRAMES, AUDIO].

Possible values:

- `CONTENT_LAYER_UNSPECIFIED`: Default value.
- `FRAMES`: Extract video frames.
- `AUDIO`: Extract audio track.
- `TRANSCRIPT`: Extract audio transcript.

**documentMetadata**: `DocumentMetadata`

Optional. Document metadata. The metadata should only be specified while the document data is presented in inline_data or file_data.

**startPage**: `integer`

Optional. 1-indexed inclusive start page.

**endPage**: `integer`

Optional. 1-indexed inclusive end page.

**contentLayers**: `string enum array`

Optional. Content layers to return. If empty, defaults to [PAGE_IMAGE] when DocumentMetadata is set. When DocumentMetadata is not set, default document processing is used (for example, page images for PDFs).

Possible values:

- `CONTENT_LAYER_UNSPECIFIED`: Default value.
- `PAGE_IMAGE`: Rendered page images.
- `PAGE_TEXT`: Extracted page text.

**spreadsheetMetadata**: `SpreadsheetMetadata`

Optional. Spreadsheet metadata. The metadata should only be specified while the spreadsheet data is presented in inline_data or file_data.

**visibleCells**: `string`

Optional. The range of cells to extract, in A1 notation (e.g. "A1:D10"). If not set, the full occupied area of the sheet is used.

**sheetIndex**: `integer`

Optional. The 1-indexed index of the sheet to extract, in workbook order. If not set, all sheets are extracted.

**contentLayers**: `string enum array`

Optional. Content layers to return. If empty, defaults to [DATA, FORMULAS] when SpreadsheetMetadata is set.

Possible values:

- `CONTENT_LAYER_UNSPECIFIED`: Default value.
- `DATA`: Cell values, merges, and formats.
- `FORMULAS`: Formula expressions and their computed results.
- `VISUAL`: A rendered image of the sheet.

**audioMetadata**: `AudioMetadata`

Optional. Audio metadata. The metadata should only be specified while the audio data is presented in inline_data or file_data.

**startOffset**: `string`

Optional. The start offset of the audio, relative to the start of the audio stream.

**endOffset**: `string`

Optional. The end offset of the audio, relative to the start of the audio stream.

**mediaProcessing**: `string enum`

Optional. How the model processes this part's media for understanding. Only meaningful for video parts (`inline_data` or `file_data` with video mime). Non-video parts ignore this field.

Possible values:

- `MEDIA_PROCESSING_UNSPECIFIED`: Defaults to model-specific processing.
- `STATIC`: Fixed-rate frame extraction. All frames placed in context.
- `AGENTIC`: Model-driven dynamic navigation. Recommended for most use cases.

**mediaResolution**: `MediaResolution`

Optional. Media resolution for the input media.

**value**: `Union type`

The media resolution level.

Union field `value` can be only one of the following:

**level**: `string enum`

The tokenization quality used for given media.

Possible values:

- `MEDIA_RESOLUTION_UNSPECIFIED`: Media resolution has not been set.
- `MEDIA_RESOLUTION_LOW`: Media resolution set to low.
- `MEDIA_RESOLUTION_MEDIUM`: Media resolution set to medium.
- `MEDIA_RESOLUTION_HIGH`: Media resolution set to high.
- `MEDIA_RESOLUTION_ULTRA_HIGH`: Media resolution set to ultra high.

**willContinue**: `boolean`

Optional. Signals that function call continues, and more responses will be returned, turning the function call into a generator. Is only applicable to NON_BLOCKING function calls, is ignored otherwise. If set to false, future responses will not be considered. It is allowed to return empty `response` with `will_continue=False` to signal that the function call is finished. This may still trigger the model generation. To avoid triggering the generation and finish the function call, additionally set `scheduling` to `SILENT`.

**scheduling**: `string enum`

Optional. Specifies how the response should be scheduled in the conversation. Only applicable to NON_BLOCKING function calls, is ignored otherwise. Defaults to WHEN_IDLE.

Possible values:

- `SCHEDULING_UNSPECIFIED`: This value is unused.
- `SILENT`: Only add the result to the conversation context, do not interrupt or trigger generation.
- `WHEN_IDLE`: Add the result to the conversation context, and prompt to generate output without interrupting ongoing generation.
- `INTERRUPT`: Add the result to the conversation context, interrupt ongoing generation and prompt to generate output.

**fileData**: `FileData`

URI based data.

**fileUri**: required `string`

URI.

**mimeType**: `string`

Optional. The IANA standard MIME type of the source data.

**displayName**: `string`

Optional. Specifies the name used to refer to this file to the model (e.g. "my_file.pdf"). Used as the file reference identifier when `verbalization_mode` is set to `REFERENCE_ONLY`.

**executableCode**: `ExecutableCode`

Code generated by the model that is meant to be executed.

**language**: required `string enum`

Programming language of the `code`.

Possible values:

- `LANGUAGE_UNSPECIFIED`: Unspecified language. This value should not be used.
- `PYTHON`: Python >= 3.10, with numpy and simpy available. Python is the default language.

**code**: required `string`

The code to be executed.

**id**: `string`

Optional. Unique identifier of the `ExecutableCode` part. The server returns the `CodeExecutionResult` with the matching `id`.

**codeExecutionResult**: `CodeExecutionResult`

Result of executing the `ExecutableCode`.

**outcome**: required `string enum`

Outcome of the code execution.

Possible values:

- `OUTCOME_UNSPECIFIED`: Unspecified status. This value should not be used.
- `OUTCOME_OK`: Code execution completed successfully. `output` contains the stdout, if any.
- `OUTCOME_FAILED`: Code execution failed. `output` contains the stderr and stdout, if any.
- `OUTCOME_DEADLINE_EXCEEDED`: Code execution ran for too long, and was cancelled. There may or may not be a partial `output` present.

**id**: `string`

Optional. The identifier of the `ExecutableCode` part this result is for. Only populated if the corresponding `ExecutableCode` has an id.

**output**: `string`

Optional. Contains stdout when code execution is successful, stderr or other description otherwise.

**toolCall**: `ToolCall`

Server-side tool call. This field is populated when the model predicts a tool invocation that should be executed on the server. The client is expected to echo this message back to the API.

**toolType**: required `ToolType`

The type of tool that was called.

Possible values:

- `TOOL_TYPE_UNSPECIFIED`: Unspecified tool type.
- `GOOGLE_SEARCH_WEB`: Google search tool, maps to Tool.google_search.search_types.web_search.
- `GOOGLE_SEARCH_IMAGE`: Image search tool, maps to Tool.google_search.search_types.image_search.
- `URL_CONTEXT`: URL context tool, maps to Tool.url_context.
- `GOOGLE_MAPS`: Google maps tool, maps to Tool.google_maps.
- `FILE_SEARCH`: File search tool, maps to Tool.file_search.
- `MEDIA_PROCESSING`: Media processing tool types (e.g. video, audio, etc.), maps to invisible tools used for multimodal understanding like GOOGLE_UNDERSTANDING_VIDEO.

**id**: `string`

Optional. Unique identifier of the tool call. The server returns the tool response with the matching `id`.

**toolName**: `string`

Optional. The name of the tool that was called.

**args**: `object`

Optional. The tool call arguments. Example: {"arg1" : "value1", "arg2" : "value2" , ...}

**toolResponse**: `ToolResponse`

The output from a server-side `ToolCall` execution. This field is populated by the client with the results of executing the corresponding `ToolCall`.

**toolType**: required `ToolType`

The type of tool that was called, matching the `tool_type` in the corresponding `ToolCall`.

Possible values:

- `TOOL_TYPE_UNSPECIFIED`: Unspecified tool type.
- `GOOGLE_SEARCH_WEB`: Google search tool, maps to Tool.google_search.search_types.web_search.
- `GOOGLE_SEARCH_IMAGE`: Image search tool, maps to Tool.google_search.search_types.image_search.
- `URL_CONTEXT`: URL context tool, maps to Tool.url_context.
- `GOOGLE_MAPS`: Google maps tool, maps to Tool.google_maps.
- `FILE_SEARCH`: File search tool, maps to Tool.file_search.
- `MEDIA_PROCESSING`: Media processing tool types (e.g. video, audio, etc.), maps to invisible tools used for multimodal understanding like GOOGLE_UNDERSTANDING_VIDEO.

**id**: `string`

Optional. The identifier of the tool call this response is for.

**response**: `object`

Optional. The tool response.

**metadata**: `Union type`

Controls extra preprocessing of data. Set this when `inline_data` or `file_data` is present to configure per-part static media preprocessing.

Union field `metadata` can be only one of the following:

**videoMetadata**: `VideoMetadata`

Optional. Video metadata. The metadata should only be specified while the video data is presented in inline_data or file_data.

**startOffset**: `string`

Optional. The start offset of the video.

**endOffset**: `string`

Optional. The end offset of the video.

**fps**: `number`

Optional. The frame rate of the video sent to the model. If not specified, the default value will be 1.0. The fps range is (0.0, 24.0].

**contentLayers**: `string enum array`

Optional. Content layers to return. If empty, defaults to [FRAMES, AUDIO].

Possible values:

- `CONTENT_LAYER_UNSPECIFIED`: Default value.
- `FRAMES`: Extract video frames.
- `AUDIO`: Extract audio track.
- `TRANSCRIPT`: Extract audio transcript.

**documentMetadata**: `DocumentMetadata`

Optional. Document metadata. The metadata should only be specified while the document data is presented in inline_data or file_data.

**startPage**: `integer`

Optional. 1-indexed inclusive start page.

**endPage**: `integer`

Optional. 1-indexed inclusive end page.

**contentLayers**: `string enum array`

Optional. Content layers to return. If empty, defaults to [PAGE_IMAGE] when DocumentMetadata is set. When DocumentMetadata is not set, default document processing is used (for example, page images for PDFs).

Possible values:

- `CONTENT_LAYER_UNSPECIFIED`: Default value.
- `PAGE_IMAGE`:

[The verbatim page text stops here, 39929 of 90193 characters in; re-fetching this URL returns the same split. What follows is a model-extracted summary, for your request, of the remaining 50264 characters.]
The supplied content doesn't include most of what you asked for. Here's what it does and doesn't cover:

**Not in the content:**
- **generateContent URL form and auth header:** Only anchor links to `/api-reference/generate-content` appear.
- **toolConfig and functionCallingConfig:** Neither is defined. `Tool` and its `functionDeclarations` are, but not how they're configured.
- **candidates[].content.parts:** No response schema appears. The `Part` fields that show up (`thought`, `thoughtSignature`, `mediaResolution`, `audioTranscription`, and others) are listed without the surrounding response structure.
- **candidates[].finishReason enum values:** Not present.
- **usageMetadata field names** (promptTokenCount, candidatesTokenCount, thoughtsTokenCount, cachedContentTokenCount, totalTokenCount): None appear.
- **promptFeedback.blockReason:** Not present.

**What is in the content:**
- **systemInstruction:** Typed as a `Content` object. The description says: "Optional. The user provided system instructions for the model." It also notes that "Only text should be used in parts." The `Content` type itself isn't defined here.
- **tools:** An array of `Tool` objects. Relevant fields include `functionDeclarations` (each with `name`, `description`, `parameters` or `parametersJsonSchema`, and `response` or `responseJsonSchema`) and `behavior`, which takes `UNSPECIFIED`, `BLOCKING`, or `NON_BLOCKING`.
- **generationConfig.thinkingConfig:** Fields are `includeThoughts` (boolean), `thinkingBudget` (integer), and `thinkingLevel` (enum: `THINKING_LEVEL_UNSPECIFIED`, `MINIMAL`, `LOW`, `MEDIUM`, `HIGH`, `XHIGH`). The content places this within the `AuthToken` config, so it may differ from the standalone generateContent request schema.

For the missing sections, you'll need the generateContent reference page itself, which the content links to but doesn't include.
</fetched-web-content>
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://openrouter.ai/docs/api-reference/chat-completion",
 "prompt": "Verbatim, please: the ChatChoice schema (finish_reason, message, index, any error field), the ChatUsage schema (exact property names incl. prompt_tokens_details.cached_tokens, completion_tokens_details.reasoning_tokens, cost), the assistant ChatMessages schema (content, tool_calls, reasoning, reasoning_details, role), the tool message schema (role, tool_call_id, content), ChatToolChoice, and any ErrorData or in-stream error schema, with the exact field names.",
 "offset": 39931
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/api-reference/generate-content",
 "prompt": "Verbatim, please, for the generateContent reference: the Tool schema (functionDeclarations, FunctionDeclaration fields including parameters vs parametersJsonSchema, and any note on which JSON Schema keywords are supported such as additionalProperties or enum), the ToolConfig and FunctionCallingConfig schema (mode enum values and allowedFunctionNames), GenerationConfig (thinkingConfig, thinkingLevel and thinkingBudget descriptions, temperature), the GenerateContentRequest body (contents, systemInstruction, tools, toolConfig), and the Part schema's thoughtSignature description. Quote exact names and enum values.",
 "offset": 39929
}
```

**Tool result:**

```
Fetched https://aistudio.google.com/api-reference/generate-content from a non-preapproved source (HTTP 200 OK, text/markdown, 90193 characters, truncated to the first 39929 from character 39929, then a model-extracted summary of the rest).
<fetched-web-content>
 Rendered page images.
- `PAGE_TEXT`: Extracted page text.

**spreadsheetMetadata**: `SpreadsheetMetadata`

Optional. Spreadsheet metadata. The metadata should only be specified while the spreadsheet data is presented in inline_data or file_data.

**visibleCells**: `string`

Optional. The range of cells to extract, in A1 notation (e.g. "A1:D10"). If not set, the full occupied area of the sheet is used.

**sheetIndex**: `integer`

Optional. The 1-indexed index of the sheet to extract, in workbook order. If not set, all sheets are extracted.

**contentLayers**: `string enum array`

Optional. Content layers to return. If empty, defaults to [DATA, FORMULAS] when SpreadsheetMetadata is set.

Possible values:

- `CONTENT_LAYER_UNSPECIFIED`: Default value.
- `DATA`: Cell values, merges, and formats.
- `FORMULAS`: Formula expressions and their computed results.
- `VISUAL`: A rendered image of the sheet.

**audioMetadata**: `AudioMetadata`

Optional. Audio metadata. The metadata should only be specified while the audio data is presented in inline_data or file_data.

**startOffset**: `string`

Optional. The start offset of the audio, relative to the start of the audio stream.

**endOffset**: `string`

Optional. The end offset of the audio, relative to the start of the audio stream.

**thought**: `boolean`

Optional. Indicates if the part is thought from the model.

**thoughtSignature**: `string`

Optional. An opaque signature for the thought so it can be reused in subsequent requests.

**partMetadata**: `object`

Custom metadata associated with the Part. Agents using genai.Part as content representation may need to keep track of the additional information. For example it can be name of a file/source from which the Part originates or a way to multiplex multiple Part streams.

**mediaResolution**: `MediaResolution`

Optional. Media resolution for the input media.

**value**: `Union type`

The media resolution level.

Union field `value` can be only one of the following:

**level**: `string enum`

The tokenization quality used for given media.

Possible values:

- `MEDIA_RESOLUTION_UNSPECIFIED`: Media resolution has not been set.
- `MEDIA_RESOLUTION_LOW`: Media resolution set to low.
- `MEDIA_RESOLUTION_MEDIUM`: Media resolution set to medium.
- `MEDIA_RESOLUTION_HIGH`: Media resolution set to high.
- `MEDIA_RESOLUTION_ULTRA_HIGH`: Media resolution set to ultra high.

**mediaProcessing**: `string enum`

Optional. How the model processes this part's media for understanding. Only meaningful for video parts (`inline_data` or `file_data` with video mime). Non-video parts ignore this field.

Possible values:

- `MEDIA_PROCESSING_UNSPECIFIED`: Defaults to model-specific processing.
- `STATIC`: Fixed-rate frame extraction. All frames placed in context.
- `AGENTIC`: Model-driven dynamic navigation. Recommended for most use cases.

**audioTranscription**: `AudioTranscription`

Optional. Audio (input or output) transcription. This is only set when this Part contains audio data.

**text**: required `string`

The transcription text of this audio segment.

**speakerLabel**: `string`

Optional. A label identifying the speaker of this audio segment (e.g. "spk_1", "spk_2"). Present when diarization is set.

**words**: `WordInfo array`

Optional. Detailed word-level transcriptions and timing details. Present when word_timestamp is set.

**word**: required `string`

Transcript of the word.

**startOffset**: `string`

Optional. Start offset in time of the word relative to the start of the audio.

**endOffset**: `string`

Optional. End offset in time of the word relative to the start of the audio.

**languageCode**: `string`

Optional. Represents the [IETF BCP-47](https://en.wikipedia.org/wiki/IETF_language_tag) language code of the detected language for this audio segment (e.g. "en", "es"). Populated automatically in `VERBATIM` transcription mode.

**speechMetadata**: `SpeechMetadata`

Optional. Metadata applied to text parts to customize how they should be spoken or synthesized, such as specifying speaker identity or speaking style.

**speaker**: `string`

Optional. Optional speaker name for multi-speaker synthesis.

**style**: `string`

Optional. Optional style instruction for the speech synthesis.

**imageMetadata**: `ImageMetadata`

Optional. Metadata describing how the model uses an input image. Only valid on parts that contain an image.

**referenceType**: `string enum`

Optional. How the model uses this image.

Possible values:

- `REFERENCE_TYPE_UNSPECIFIED`: Default value. No masked-editing role is assigned to the image.
- `BASE_IMAGE`: The image to edit; the mask is applied to it. At most one per turn. If no image is marked, the model selects the image to edit.
- `MASK`: A mask over the base image. White pixels mark the area to edit. Exactly one per masked edit; must match the base image's size.

**role**: `string`

Optional. The producer of the content. Must be either 'user' or 'model'. Useful to set for multi-turn conversations, otherwise can be left blank or unset.

### Environment {#Resource:Environment}

An execution environment for an agent.

**Properties:**

**id**: required `string`

Output only. The ID of the environment.

**sources**: `Source array`

Sources to be mounted into the environment.

**type**: `string enum`

Possible values:

- `TYPE_UNSPECIFIED`
- `GCS`: A Cloud Storage bucket.
- `INLINE`: Inline content.
- `REPOSITORY`: A generic repository. The protocol prefix in the source URL identifies the provider (e.g., github://, gcs://).

**source**: `string`

The source of the environment. For Cloud Storage, this is the Cloud Storage path. For GitHub, this is the GitHub path.

**target**: `string`

Where the source should appear in the environment.

**content**: `string`

The inline content if `type` is `INLINE`.

**encoding**: `string`

Optional encoding for inline content (e.g. `base64`).

**created**: `string`

Output only. The time at which the environment was created in ISO 8601 format (YYYY-MM-DDThh:mm:ssZ).

**updated**: `string`

Output only. The time at which the environment was last updated in ISO 8601 format (YYYY-MM-DDThh:mm:ssZ).

**lastAccessed**: `string`

Output only. The time at which the environment was last accessed in ISO 8601 format (YYYY-MM-DDThh:mm:ssZ).

**status**: `string enum`

Output only. The status of the environment container.

Possible values:

- `STATUS_UNSPECIFIED`: Output only. The status of the environment container.
- `ACTIVE`: Output only. The status of the environment container.
- `EXPIRED`: Output only. The status of the environment container.

**network**: `Union type`

Network configuration for the environment.

Union field `network` can be only one of the following:

**networkAllowlist**: `EnvironmentNetworkEgressAllowlist`

Allow only specific domains.

**allowlist**: `EgressRule array`

List of allowed domains and their configurations. Set to `"disabled"` to block all network egress.

**domain**: `string`

Domain to allow outbound requests to. Supports wildcards (e.g. '*.googleapis.com'). Use '*' to allow all domains.

**transform**: `object`

Headers to inject into requests matching this rule. Key: header name (e.g., "Authorization"). Value: header value (e.g., "Bearer your-token").

**credential**: `string`

Optional. Reference to a server-managed Credential resource by ID.

**mode**: `string enum`

Network egress mode. Set via the `"allowlist": "disabled"` short form; must be the only rule in the allowlist and cannot be combined with `domain`, `transform` or `credential`.

Possible values:

- `NETWORK_MODE_UNSPECIFIED`: Default value. Unused.
- `DISABLED`: All network egress is blocked.

**networkMode**: `string enum`

Network egress mode.

Possible values:

- `NETWORK_MODE_UNSPECIFIED`: Default value. Unused.
- `DISABLED`: All network egress is blocked.

**fileCount**: `string`

Output only. The number of files in the environment, output only.

**sizeBytes**: `string`

Output only. The total size of the environment files in bytes, output only.

**mode**: `string enum`

Output only. The compute lifecycle mode for this environment.

Possible values:

- `ENVIRONMENT_MODE_UNSPECIFIED`: Output only. The compute lifecycle mode for this environment.
- `ON_DEMAND`: Output only. The compute lifecycle mode for this environment.
- `SELF_HOSTED`: Output only. The compute lifecycle mode for this environment.

**customConfig**: `object`

Output only. Arbitrary customer-defined JSON configuration passed through to the self-hosted environment poller. Only populated for `self_hosted` environments when configured.

**environmentKey**: `string`

Output only. Secret token generated upon environment creation for self_hosted environments. Used by the self-hosted sandbox daemon to authenticate polling and streaming requests. Only returned when the environment is created; omitted when getting or listing environments later.

### Schema {#Resource:Schema}

The [`Schema`](/api-reference/generate-content#Resource:Schema) object allows the definition of input and output data types.
These types can be objects, but also primitives and arrays.
Represents a select subset of an [OpenAPI 3.0 schema
object](https://spec.openapis.org/oas/v3.0.3#schema).

**Properties:**

**type**: required `Type`

Data type.

Possible values:

- `TYPE_UNSPECIFIED`: Not specified, should not be used.
- `STRING`: String type.
- `NUMBER`: Number type.
- `INTEGER`: Integer type.
- `BOOLEAN`: Boolean type.
- `ARRAY`: Array type.
- `OBJECT`: Object type.
- `NULL`: Null type.

**format**: `string`

Optional. The format of the data. Any value is allowed, but most do not trigger any special functionality.

**title**: `string`

Optional. The title of the schema.

**description**: `string`

Optional. A brief description of the parameter. This could contain examples of use. Parameter description may be formatted as Markdown.

**nullable**: `boolean`

Optional. Indicates if the value may be null.

**enum**: `string array`

Optional. Possible values of the element of Type.STRING with enum format. For example we can define an Enum Direction as : {type:STRING, format:enum, enum:["EAST", NORTH", "SOUTH", "WEST"]}

**items**: [`Schema`](/api-reference/generate-content#Resource:Schema)

Optional. Schema of the elements of Type.ARRAY.

**maxItems**: `string`

Optional. Maximum number of the elements for Type.ARRAY.

**minItems**: `string`

Optional. Minimum number of the elements for Type.ARRAY.

**properties**: `object`

Optional. Properties of Type.OBJECT.

**required**: `string array`

Optional. Required properties of Type.OBJECT.

**minProperties**: `string`

Optional. Minimum number of the properties for Type.OBJECT.

**maxProperties**: `string`

Optional. Maximum number of the properties for Type.OBJECT.

**minimum**: `number`

Optional. SCHEMA FIELDS FOR TYPE INTEGER and NUMBER Minimum value of the Type.INTEGER and Type.NUMBER

**maximum**: `number`

Optional. Maximum value of the Type.INTEGER and Type.NUMBER

**minLength**: `string`

Optional. SCHEMA FIELDS FOR TYPE STRING Minimum length of the Type.STRING

**maxLength**: `string`

Optional. Maximum length of the Type.STRING

**pattern**: `string`

Optional. Pattern of the Type.STRING to restrict a string to a regular expression.

**example**: `object`

Optional. Example of the object. Will only populated when the object is the root.

**anyOf**: [`Schema`](/api-reference/generate-content#Resource:Schema) `array`

Optional. The value should be validated against any (one or more) of the subschemas in the list.

**propertyOrdering**: `string array`

Optional. The order of the properties. Not a standard field in open api spec. Used to determine the order of the properties in the response.

**default**: `object`

Optional. Default value of the field. Per JSON Schema, this field is intended for documentation generators and doesn't affect validation. Thus it's included here and ignored so that developers who send schemas with a `default` field don't get unknown-field errors.

### Tool {#Resource:Tool}

Tool details that the model may use to generate response.

A [`Tool`](/api-reference/generate-content#Resource:Tool) is a piece of code that enables the system to interact with
external systems to perform an action, or set of actions, outside of
knowledge and scope of the model.

**Properties:**

**functionDeclarations**: `FunctionDeclaration array`

Optional. A list of `FunctionDeclarations` available to the model that can be used for function calling. The model or system does not execute the function. Instead the defined function may be returned as a FunctionCall with arguments to the client side for execution. The model may decide to call a subset of these functions by populating FunctionCall in the response. The next conversation turn may contain a FunctionResponse with the Content.role "function" generation context for the next model turn.

**name**: required `string`

The name of the function. Must be a-z, A-Z, 0-9, or contain underscores, colons, dots, and dashes, with a maximum length of 128.

**description**: required `string`

A brief description of the function.

**parameters**: [`Schema`](/api-reference/generate-content#Resource:Schema)

Optional. Describes the parameters to this function. Reflects the Open API 3.03 Parameter Object string Key: the name of the parameter. Parameter names are case sensitive. Schema Value: the Schema defining the type used for the parameter.

**parametersJsonSchema**: `object`

Optional. Describes the parameters to the function in JSON Schema format. The schema must describe an object where the properties are the parameters to the function. For example: `{ "type": "object", "properties": { "name": { "type": "string" }, "age": { "type": "integer" } }, "additionalProperties": false, "required": ["name", "age"], "propertyOrdering": ["name", "age"] }` This field is mutually exclusive with `parameters`.

**response**: [`Schema`](/api-reference/generate-content#Resource:Schema)

Optional. Describes the output from this function in JSON Schema format. Reflects the Open API 3.03 Response Object. The Schema defines the type used for the response value of the function.

**responseJsonSchema**: `object`

Optional. Describes the output from this function in JSON Schema format. The value specified by the schema is the response value of the function. This field is mutually exclusive with `response`.

**behavior**: `string enum`

Optional. Specifies the function Behavior. Currently only supported by the BidiGenerateContent method.

Possible values:

- `UNSPECIFIED`: This value is unused.
- `BLOCKING`: If set, the system will wait to receive the function response before continuing the conversation.
- `NON_BLOCKING`: If set, the system will not wait to receive the function response. Instead, it will attempt to handle function responses as they become available while maintaining the conversation between the user and the model.

**googleSearchRetrieval**: `GoogleSearchRetrieval`

Optional. Retrieval tool that is powered by Google search.

**dynamicRetrievalConfig**: `DynamicRetrievalConfig`

Specifies the dynamic retrieval configuration for the given source.

**mode**: `string enum`

The mode of the predictor to be used in dynamic retrieval.

Possible values:

- `MODE_UNSPECIFIED`: Always trigger retrieval.
- `MODE_DYNAMIC`: Run retrieval only when system decides it is necessary.

**dynamicThreshold**: `number`

The threshold to be used in dynamic retrieval. If not set, a system default value is used.

**codeExecution**: `CodeExecution`

Optional. Enables the model to execute code as part of generation.

**googleSearch**: `GoogleSearch`

Optional. GoogleSearch tool type. Tool to support Google Search in Model. Powered by Google.

**timeRangeFilter**: `Interval`

Optional. Filter search results to a specific time range. If customers set a start time, they must set an end time (and vice versa).

**startTime**: `string`

Optional. Inclusive start of the interval. If specified, a Timestamp matching this interval will have to be the same or after the start.

**endTime**: `string`

Optional. Exclusive end of the interval. If specified, a Timestamp matching this interval will have to be before the end.

**searchTypes**: `SearchTypes`

Optional. The set of search types to enable. If not set, web search is enabled by default.

**webSearch**: `WebSearch`

Optional. Enables web search. Only text results are returned.

**imageSearch**: `ImageSearch`

Optional. Enables image search. Image bytes are returned.

**computerUse**: `ComputerUse`

Optional. Tool to support the model interacting directly with the computer. If enabled, it automatically populates computer-use specific Function Declarations.

**environment**: required `string enum`

The environment being operated.

Possible values:

- `ENVIRONMENT_UNSPECIFIED`: Defaults to browser.
- `ENVIRONMENT_BROWSER`: Operates in a web browser.
- `ENVIRONMENT_MOBILE`: Operates in a mobile environment.
- `ENVIRONMENT_DESKTOP`: Operates in a desktop environment.

**excludedPredefinedFunctions**: `string array`

Optional. By default, predefined functions are included in the final model call. Some of them can be explicitly excluded from being automatically included. This can serve two purposes: 1. Using a more restricted / different action space. 2. Improving the definitions / instructions of predefined functions.

**enablePromptInjectionDetection**: `boolean`

Optional. Whether enable the prompt injection detection check on computer-use request.

**disabledSafetyPolicies**: `string enum array`

Optional. Disabled safety policies for computer use.

Possible values:

- `SAFETY_POLICY_UNSPECIFIED`: Unspecified safety policy.
- `FINANCIAL_TRANSACTIONS`: Safety policy for financial transactions.
- `SENSITIVE_DATA_MODIFICATION`: Safety policy for sensitive data modification.
- `COMMUNICATION_TOOL`: Safety policy for communication tools (e.g. Gmail, Chat, Meet).
- `ACCOUNT_CREATION`: Safety policy for account creation.
- `DATA_MODIFICATION`: Safety policy for data modification.
- `USER_CONSENT_MANAGEMENT`: Safety policy for user consent management.
- `LEGAL_TERMS_AND_AGREEMENTS`: Safety policy for legal terms and agreements.

**urlContext**: `UrlContext`

Optional. Tool to support URL context retrieval.

**fileSearch**: `FileSearch`

Optional. FileSearch tool type. Tool to retrieve knowledge from Semantic Retrieval corpora.

**fileSearchStoreNames**: required `string array`

The names of the file_search_stores to retrieve from. Example: `fileSearchStores/my-file-search-store-123`

**topK**: `integer`

Optional. The number of semantic retrieval chunks to retrieve.

**metadataFilter**: `string`

Optional. Metadata filter to apply to the semantic retrieval documents and chunks.

**mcpServers**: `McpServer array`

Optional. MCP Servers to connect to.

**transport**: `Union type`

The transport to use to connect to the MCPServer.

Union field `transport` can be only one of the following:

**streamableHttpTransport**: `StreamableHttpTransport`

A transport that can stream HTTP requests and responses.

**url**: `string`

The full URL for the MCPServer endpoint. Example: "https://api.example.com/mcp"

**headers**: `object`

Optional: Fields for authentication headers, timeouts, etc., if needed.

**timeout**: `string`

HTTP timeout for regular operations.

**sseReadTimeout**: `string`

Timeout for SSE read operations.

**terminateOnClose**: `boolean`

Whether to close the client session when the transport closes.

**name**: `string`

The name of the MCPServer.

**googleMaps**: `GoogleMaps`

Optional. Tool that allows grounding the model's response with geospatial context related to the user's query.

**enableWidget**: `boolean`

Optional. Whether to return a widget context token in the GroundingMetadata of the response. Developers can use the widget context token to render a Google Maps widget with geospatial context related to the places that the model references in the response.

### AuthToken {#Resource:AuthToken}

A request to create an ephemeral authentication token.

**Properties:**

**config**: `Union type`

The method-specific configuration for the resulting token.

Union field `config` can be only one of the following:

**bidiGenerateContentSetup**: `BidiGenerateContentSetup`

Optional. Input only. Immutable. Configuration specific to `BidiGenerateContent`.

**model**: required `string`

The model's resource name. This serves as an ID for the Model to use. Format: `models/{model}`

**generationConfig**: `GenerationConfig`

Optional. Generation config. The following fields are not supported:

- `response_logprobs`
- `response_mime_type`
- `logprobs`
- `response_schema`
- `response_json_schema`
- `stop_sequence`
- `skip_response_cache`
- `routing_config`
- `audio_timestamp`

**candidateCount**: `integer`

Optional. Number of generated responses to return. If unset, this will default to 1. Please note that this doesn't work for previous generation models (Gemini 1.0 family)

**stopSequences**: `string array`

Optional. The set of character sequences (up to 5) that will stop output generation. If specified, the API will stop at the first appearance of a `stop_sequence`. The stop sequence will not be included as part of the response.

**maxOutputTokens**: `integer`

Optional. The maximum number of tokens to include in a response candidate. Note: The default value varies by model, see the `Model.output_token_limit` attribute of the `Model` returned from the `getModel` function.

**temperature**: `number`

Optional. Controls the randomness of the output. Note: The default value varies by model, see the `Model.temperature` attribute of the `Model` returned from the `getModel` function. Values can range from [0.0, 2.0]. This field is no longer supported and is silently ignored on Gemini 3.6 Flash and newer models.

**topP**: `number`

Optional. The maximum cumulative probability of tokens to consider when sampling. The model uses combined Top-k and Top-p (nucleus) sampling. Tokens are sorted based on their assigned probabilities so that only the most likely tokens are considered. Top-k sampling directly limits the maximum number of tokens to consider, while Nucleus sampling limits the number of tokens based on the cumulative probability. Note: The default value varies by `Model` and is specified by the`Model.top_p` attribute returned from the `getModel` function. An empty `top_k` attribute indicates that the model doesn't apply top-k sampling and doesn't allow setting `top_k` on requests. This field is no longer supported and is silently ignored on Gemini 3.6 Flash and newer models.

**topK**: `integer`

Optional. The maximum number of tokens to consider when sampling. Gemini models use Top-p (nucleus) sampling or a combination of Top-k and nucleus sampling. Top-k sampling considers the set of `top_k` most probable tokens. Models running with nucleus sampling don't allow top_k setting. Note: The default value varies by `Model` and is specified by the`Model.top_p` attribute returned from the `getModel` function. An empty `top_k` attribute indicates that the model doesn't apply top-k sampling and doesn't allow setting `top_k` on requests. This field is no longer supported and is silently ignored on Gemini 3.6 Flash and newer models.

**seed**: `integer`

Optional. Seed used in decoding. If not set, the request uses a randomly generated seed.

**responseMimeType**: `string`

Optional. MIME type of the generated candidate text. Supported MIME types are: `text/plain`: (default) Text output. `application/json`: JSON response in the response candidates. `text/x.enum`: ENUM as a string response in the response candidates. Refer to the [docs](/docs/file-input-methods#text-file-types) for a list of all supported text MIME types.

**responseJsonSchema**: `object`

Optional. An internal detail. Use `responseJsonSchema` rather than this field.

**presencePenalty**: `number`

Optional. Presence penalty applied to the next token's logprobs if the token has already been seen in the response. This penalty is binary on/off and not dependant on the number of times the token is used (after the first). Use frequency_penalty for a penalty that increases with each use. A positive penalty will discourage the use of tokens that have already been used in the response, increasing the vocabulary. A negative penalty will encourage the use of tokens that have already been used in the response, decreasing the vocabulary.

**frequencyPenalty**: `number`

Optional. Frequency penalty applied to the next token's logprobs, multiplied by the number of times each token has been seen in the respponse so far. A positive penalty will discourage the use of tokens that have already been used, proportional to the number of times the token has been used: The more a token is used, the more difficult it is for the model to use that token again increasing the vocabulary of responses. Caution: A *negative* penalty will encourage the model to reuse tokens proportional to the number of times the token has been used. Small negative values will reduce the vocabulary of a response. Larger negative values will cause the model to start repeating a common token until it hits the max_output_tokens limit.

**responseLogprobs**: `boolean`

Optional. If true, export the logprobs results in response.

**logprobs**: `integer`

Optional. Only valid if response_logprobs=True. This sets the number of top logprobs, including the chosen candidate, to return at each decoding step in the Candidate.logprobs_result. The number must be in the range of [0, 20].

**enableEnhancedCivicAnswers**: `boolean`

Optional. Enables enhanced civic answers. It may not be available for all models.

**responseModalities**: `string enum array`

Optional. The requested modalities of the response. Represents the set of modalities that the model can return, and should be expected in the response. This is an exact match to the modalities of the response. A model may have multiple combinations of supported modalities. If the requested modalities do not match any of the supported combinations, an error will be returned. An empty list is equivalent to requesting only text.

Possible values:

- `MODALITY_UNSPECIFIED`: Default value.
- `TEXT`: Indicates the model should return text.
- `IMAGE`: Indicates the model should return images.
- `AUDIO`: Indicates the model should return audio.

**speechConfig**: `SpeechConfig`

Optional. The speech generation config.

**voiceConfig**: `VoiceConfig`

The configuration in case of single-voice output.

**voiceConfig**: `Union type`

The configuration for the speaker to use.

Union field `voiceConfig` can be only one of the following:

**prebuiltVoiceConfig**: `PrebuiltVoiceConfig`

The configuration for the prebuilt voice to use.

**voiceName**: `string`

Optional. The name of the preset voice to use.

**voice**: `string`

Optional. The speaker identifier for synthesis. Supported formats:

- Speaker name for prebuilt voices (for example, `Orus` or `Kore`).
- Voice ID for stored voices (for example, `voice_xxx`).
- Voice replication key (for example, `voicekey_xxx`).

**multiSpeakerVoiceConfig**: `MultiSpeakerVoiceConfig`

Optional. The configuration for the multi-speaker setup. It is mutually exclusive with the voice_config field.

**speakerVoiceConfigs**: required `SpeakerVoiceConfig array`

All the enabled speaker voices.

**speaker**: required `string`

The name of the speaker to use. Should be the same as in the prompt.

**voiceConfig**: required `VoiceConfig`

The configuration for the voice to use.

**voiceConfig**: `Union type`

The configuration for the speaker to use.

Union field `voiceConfig` can be only one of the following:

**prebuiltVoiceConfig**: `PrebuiltVoiceConfig`

The configuration for the prebuilt voice to use.

**voiceName**: `string`

Optional. The name of the preset voice to use.

**voice**: `string`

Optional. The speaker identifier for synthesis. Supported formats:

- Speaker name for prebuilt voices (for example, `Orus` or `Kore`).
- Voice ID for stored voices (for example, `voice_xxx`).
- Voice replication key (for example, `voicekey_xxx`).

**languageCode**: `string`

Optional. The IETF [BCP-47](https://www.rfc-editor.org/rfc/bcp/bcp47.txt) language code that the user configured the app to use. Used for speech recognition and synthesis. Valid values are: `de-DE`, `en-AU`, `en-GB`, `en-IN`, `en-US`, `es-US`, `fr-FR`, `hi-IN`, `pt-BR`, `ar-XA`, `es-ES`, `fr-CA`, `id-ID`, `it-IT`, `ja-JP`, `tr-TR`, `vi-VN`, `bn-IN`, `gu-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `ta-IN`, `te-IN`, `nl-NL`, `ko-KR`, `cmn-CN`, `pl-PL`, `ru-RU`, and `th-TH`.

**textNormalization**: `string enum`

Optional. Controls text normalization before speech synthesis.

Possible values:

- `TEXT_NORMALIZATION_UNSPECIFIED`: Unspecified text normalization mode. Defaults to `AUTO`.
- `AUTO`: Automatically determines whether to apply text normalization based on the model and speech mode.
- `ENABLED`: Enables text normalization for numbers, currencies, dates, and units.
- `DISABLED`: Disables text normalization for pre-normalized or phonetic inputs.

**thinkingConfig**: `ThinkingConfig`

Optional. Config for thinking features. An error will be returned if this field is set for models that don't support thinking.

**includeThoughts**: `boolean`

Indicates whether to include thoughts in the response. If true, thoughts are returned only when available.

**thinkingBudget**: `integer`

The number of thoughts tokens that the model should generate.

**thinkingLevel**: `string enum`

Optional. Controls the maximum depth of the model's internal reasoning process before it produces a response. The default value is model-dependent. Refer to the [Thinking levels guide](/docs/thinking#thinking-levels) for more details. Recommended for Gemini 3 or later models. Use with earlier models results in an error.

Possible values:

- `THINKING_LEVEL_UNSPECIFIED`: Default value.
- `MINIMAL`: Little to no thinking.
- `LOW`: Low thinking level.
- `MEDIUM`: Medium thinking level.
- `HIGH`: High thinking level.
- `XHIGH`: XHigh thinking level.

**imageConfig**: `ImageConfig`

Optional. Config for image generation. An error will be returned if this field is set for models that don't support these config options.

**aspectRatio**: `string`

Optional. The aspect ratio of the image to generate. Supported aspect ratios: `1:1`, `1:4`, `4:1`, `1:8`, `8:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, or `21:9`. If not specified, the model will choose a default aspect ratio based on any reference images provided.

**imageSize**: `string`

Optional. Specifies the size of generated images. Supported values are `512`, `1K`, `2K`, `4K`. If not specified, the model will use default value `1K`.

**background**: `string enum`

Optional. Background transparency mode for generated images.

Possible values:

- `BACKGROUND_UNSPECIFIED`: Default value. Treated as `AUTO`.
- `AUTO`: The model automatically decides whether the background is transparent or opaque based on the prompt. Supported when the output MIME type is `image/png`, `image/jpeg`, or unset (when unset, transparent images are returned as `image/png` and opaque images as `image/jpeg`).
- `TRANSPARENT`: Generates an image with a transparent background. Supported when the output MIME type is `image/png` or unset (unset returns `image/png`); fails with `INVALID_ARGUMENT` when the output MIME type is `image/jpeg`.
- `OPAQUE`: Generates an image with an opaque background.

**task**: `string enum`

Optional. Optional image task. If not set, the model decides what to do from the prompt and input images.

Possible values:

- `TASK_UNSPECIFIED`: The model decides what to do from the prompt and input images.
- `UPSCALE`: Upscales the input images to `image_size` without changing their content. Returns one image per input image, in input order.
- `SVG_LAYERING`: Generates an image as separate SVG layers.

**mediaResolution**: `string enum`

Optional. If specified, the media resolution specified will be used.

Possible values:

- `MEDIA_RESOLUTION_UNSPECIFIED`: Media resolution has not been set.
- `MEDIA_RESOLUTION_LOW`: Media resolution set to low (64 tokens).
- `MEDIA_RESOLUTION_MEDIUM`: Media resolution set to medium (256 tokens).
- `MEDIA_RESOLUTION_HIGH`: Media resolution set to high (zoomed reframing with 256 tokens).

**enableAffectiveDialog**: `boolean`

Optional. If enabled, the model will detect emotions and adapt its responses accordingly.

**responseFormat**: `ResponseFormatConfig`

Optional. Configuration for the response output format. Allows specifying output configuration per modality (text, audio, image) in a flat structure.

**text**: `TextResponseFormat`

Optional. Text output format configuration.

**mimeType**: `string enum`

Optional. The MIME type of the text output.

Possible values:

- `MIME_TYPE_UNSPECIFIED`: Default value. This value is unused.
- `APPLICATION_JSON`: JSON output format.
- `TEXT_PLAIN`: Plain text output format.

**schema**: `object`

Optional. The JSON schema that the output should conform to. Only applicable when mime_type is APPLICATION_JSON.

**audio**: `AudioResponseFormat`

Optional. Audio output format configuration.

**mimeType**: `string enum`

Optional. The MIME type of the audio output.

Possible values:

- `MIME_TYPE_UNSPECIFIED`: Default value. This value is unused.
- `AUDIO_MP3`: MP3 audio format.
- `AUDIO_OGG_OPUS`: OGG Opus audio format.
- `AUDIO_L16`: Raw PCM (L16) audio format.
- `AUDIO_WAV`: WAV audio format.
- `AUDIO_ALAW`: A-law audio format.
- `AUDIO_MULAW`: Mu-law audio format.

**delivery**: `string enum`

Optional. The delivery mode for the audio output.

Possible values:

- `DELIVERY_UNSPECIFIED`: Default value. This value is unused.
- `INLINE`: Audio data is returned inline in the response.
- `URI`: Audio data is returned as a URI.

**sampleRate**: `integer`

Optional. Sample rate in Hz.

**bitRate**: `integer`

Optional. Bit rate in bits per second (bps). Only applicable for compressed formats (MP3, Opus).

**image**: `ImageResponseFormat`

Optional. Image output format configuration.

**mimeType**: `string enum`

Optional. The MIME type of the image output.

Possible values:

- `MIME_TYPE_UNSPECIFIED`: Default value. This value is unused.
- `IMAGE_JPEG`: JPEG image format.
- `IMAGE_PNG`: PNG image format.

**delivery**: `string enum`

Optional. The delivery mode for the image output.

Possible values:

- `DELIVERY_UNSPECIFIED`: Default value. This value is unused.
- `INLINE`: Image data is returned inline in the response.
- `URI`: Image data is returned as a URI.

**aspectRatio**: `string enum`

Optional. The aspect ratio for the image output.

Possible values:

- `ASPECT_RATIO_UNSPECIFIED`: Default value. This value is unused.
- `ASPECT_RATIO_ONE_BY_ONE`: 1:1 aspect ratio.
- `ASPECT_RATIO_TWO_BY_THREE`: 2:3 aspect ratio.
- `ASPECT_RATIO_THREE_BY_TWO`: 3:2 aspect ratio.
- `ASPECT_RATIO_THREE_BY_FOUR`: 3:4 aspect ratio.
- `ASPECT_RATIO_FOUR_BY_THREE`: 4:3 aspect ratio.
- `ASPECT_RATIO_FOUR_BY_FIVE`: 4:5 aspect ratio.
- `ASPECT_RATIO_FIVE_BY_FOUR`: 5:4 aspect ratio.
- `ASPECT_RATIO_NINE_BY_SIXTEEN`: 9:16 aspect ratio.
- `ASPECT_RATIO_SIXTEEN_BY_NINE`: 16:9 aspect ratio.
- `ASPECT_RATIO_TWENTY_ONE_BY_NINE`: 21:9 aspect ratio.
- `ASPECT_RATIO_ONE_BY_EIGHT`: 1:8 aspect ratio.
- `ASPECT_RATIO_EIGHT_BY_ONE`: 8:1 aspect ratio.
- `ASPECT_RATIO_ONE_BY_FOUR`: 1:4 aspect ratio.
- `ASPECT_RATIO_FOUR_BY_ONE`: 4:1 aspect ratio.

**imageSize**: `string enum`

Optional. The size of the image output.

Possible values:

- `IMAGE_SIZE_UNSPECIFIED`: Default value. This value is unused.
- `IMAGE_SIZE_FIVE_TWELVE`: 512px image size.
- `IMAGE_SIZE_ONE_K`: 1K image size.
- `IMAGE_SIZE_TWO_K`: 2K image size.
- `IMAGE_SIZE_FOUR_K`: 4K image size.

**translationConfig**: `TranslationConfig`

Optional. Config for real-time speech-to-speech translation. Supported only by the Live API (`BidiGenerateContent` / `BidiGenerateContentConstrained` over WebSockets) with Live Translate models such as `gemini-4-live-translate`. Not supported by unary `generateContent`, `streamGenerateContent`, or the Batch API.

**targetLanguageCode**: required `string`

The target language for translation. Supported values are BCP-47 language codes (e.g. "en", "es", "fr").

**echoTargetLanguage**: `boolean`

Optional. If true, the model will generate audio when the target language is spoken, essentially it will parrot the input. If false, we will not produce audio for the target language.

**audioTranscriptionConfig**: `AudioTranscriptionConfig`

Optional. Config for audio transcription (speech recognition).

**languageCodes**: `string array`

Optional. BCP-47 language codes providing hints about the languages present in the audio. If omitted or empty, defaults to automatic language detection.

**customVocabulary**: `string array`

Optional. A list of custom vocabulary phrases to bias the speech recognition model toward recognizing specific terms (product names, proper nouns, jargon).

**wordTimestamp**: `boolean`

Optional. Configures word-level timestamp generation.

**diarization**: `boolean`

Optional. Configures speaker diarization.

**sourceText**: `string`

Optional. The source text to be edited or rewritten via voice instructions. When provided in `SMART` mode, the model evaluates the audio input against this text and emits the complete replacement text in the candidate response rather than appending to it.

**mode**: `string enum`

Optional. Configures transcription mode. Supported values: `VERBATIM`, `SMART`. If unspecified, defaults to `VERBATIM` transcription. In `SMART` mode, the model performs disfluency removal (eliminating filler words, repetitions, and false starts), light grammatical cleanup, automatic formatting (paragraphs, bullet points, numbered lists), and minor user edits (inline self-corrections). Timestamps and diarization are incompatible with mode `SMART`.

Possible values:

- `MODE_UNSPECIFIED`: Unspecified transcription mode.
- `VERBATIM`: Verbatim transcription mode.
- `SMART`: Smart transcription mode.

**systemInstruction**: [`Content`](/api-reference/generate-content#Resource:Content)

Optional. The user provided system instructions for the model. Note: Only text should be used in parts and content in each part will be in a separate paragraph.

**tools**: [`Tool`](/api-reference/generate-content#Resource:Tool) `array`

Optional. A list of `Tools` the model may use to generate the next response. A [`Tool`](/api-reference/generate-content#Resource:Tool) is a piece of code that enables the system to interact with external systems to perform an action, or set of actions, outside of knowledge and scope of the model.

**realtimeInputConfig**: `RealtimeInputConfig`

Optional. Configures the handling of realtime input.

**automaticActivityDetection**: `AutomaticActivityDetection`

Optional. If not set, automatic activity detection is enabled by default. If automatic voice detection is disabled, the client must send activity signals.

**disabled**: `boolean`

Optional. If enabled (the default), detected voice and text input count as activity. If disabled, the client must send activity signals.

**startOfSpeechSensitivity**: `string enum`

Optional. Determines how likely speech is to be detected.

Possible values:

- `START_SENSITIVITY_UNSPECIFIED`: The default is START_SENSITIVITY_HIGH.
- `START_SENSITIVITY_HIGH`: Automatic detection will detect the start of speech more often.
- `START_SENSITIVITY_LOW`: Automatic detection will detect the start of speech less often.

**prefixPaddingMs**: `integer`

Optional. The duration of audio in milliseconds to include before speech is detected. This look-back ensures the model captures the full onset of speech, including the first syllable, which may start before voice activity de

[The verbatim page text stops here, 79858 of 90193 characters in; re-fetching this URL returns the same split. What follows is a model-extracted summary, for your request, of the remaining 10335 characters.]
The page you provided doesn't include the generateContent reference sections you asked for. It documents the Live API's BidiGenerateContent session setup and ephemeral auth tokens. It doesn't contain:

- Tool schema, `functionDeclarations`, `FunctionDeclaration`, `parameters`, `parametersJsonSchema`, or supported JSON Schema keywords
- `ToolConfig` or `FunctionCallingConfig`, including `mode` values and `allowedFunctionNames`
- `GenerationConfig`, `thinkingConfig`, `thinkingLevel`, `thinkingBudget`, or `temperature`
- `GenerateContentRequest` fields (`contents`, `systemInstruction`, `tools`, `toolConfig`)
- `Part` schema or `thoughtSignature`

The page does contain a `mode` enum, but it belongs to the transcription config, not function calling. Its description reads: "Optional. Configures transcription mode. Supported values: `VERBATIM`, `SMART`."

To get the generateContent reference, fetch the page that documents that method and its schema objects.
</fetched-web-content>
```

**Tool result:**

```
Fetched https://openrouter.ai/docs/api-reference/chat-completion from a non-preapproved source (HTTP 200 OK, text/markdown, 235243 characters, truncated to the first 39931 from character 39931, then a model-extracted summary of the rest; the final 55381 characters were not read — to read on, call WebFetch again with the same url and offset: 179862).
<fetched-web-content>
   message: Provider returned error
      properties:
        error:
          $ref: '#/components/schemas/ProviderOverloadedResponseErrorData'
        openrouter_metadata:
          additionalProperties: {}
          type:
            - object
            - 'null'
        user_id:
          type:
            - string
            - 'null'
      required:
        - error
      type: object
    AnthropicCacheControlDirective:
      description: >-
        Enable automatic prompt caching. When set at the top level, the system
        automatically applies cache breakpoints to the last cacheable block in
        the request. When set on an individual content block, it marks an
        explicit cache breakpoint; block-level markers also work on OpenAI
        models that support explicit prompt caching — OpenRouter converts them
        to the provider's native format.
      example:
        type: ephemeral
      properties:
        ttl:
          $ref: '#/components/schemas/AnthropicCacheControlTtl'
        type:
          enum:
            - ephemeral
          type: string
      required:
        - type
      type: object
    ChatDebugOptions:
      description: Debug options for inspecting request transformations (streaming only)
      example:
        echo_upstream_body: true
      properties:
        echo_upstream_body:
          description: >-
            If true, includes the transformed upstream request body in a debug
            chunk at the start of the stream. Only works with streaming mode.
          example: true
          type: boolean
      type: object
    DeferredToolsControl:
      description: >-
        Opt-in versioned router-level deferred-tool protocol. Replay assistant
        reasoning unchanged on continuation. The portable profile needs the
        catalog unchanged across a continuation; the universal profile accepts a
        changed catalog and, with `announce_catalog_changes`, tells the model
        about it.
      example:
        profile: portable
        protocol: v1
        search:
          max_results: 5
          type: bm25
        validation: runtime
      properties:
        announce_catalog_changes:
          description: >-
            Universal profile only. When true, a catalog whose deferred tools
            changed between two of the model's own turns (a client that connects
            MCP servers while the model works) is re-announced before the next
            model turn, with the sources added, changed and removed since the
            previous index, or that no deferred tools remain. Applies when the
            router lists the catalog itself; a client whose own tool search was
            adopted lists its deferred tools itself and is not re-announced. The
            announcement shares the result budget of the turn and is skipped
            when it does not fit. Absent or false: the catalog index is
            announced on a user turn only.
          type: boolean
        cascade_mode:
          description: >-
            How a universal `tool_search` query reaches the client's own tool
            search. Absent or `keywords`: a `select:` query becomes the words of
            the selected names and the limit is always filled. `native`: a
            `select:` query passes through verbatim when the client search
            documents `select:`, and the limit field is sent only when the model
            gave one, unless the client search requires it, in which case its
            documented default is sent. A tool the client sent with
            `defer_loading: true` that universal keeps direct is forwarded with
            that flag, so the provider loads it through the client search as it
            would without universal. Experimental.
          enum:
            - keywords
            - native
          type: string
        hint:
          description: >-
            Universal profile only. Caller text announced to the model with the
            deferred catalog before its first turn, for example which sources
            the task needs. Repeated only when it changes. Trimmed before the
            length bounds apply. Recorded in the `catalog_index` discovery
            record of the response, so it is replayed with the conversation.
          maxLength: 2000
          minLength: 1
          type: string
        interface:
          description: >-
            How the universal profile exposes the hidden catalog to the
            provider. Absent or `wrappers`: the `tool_search` and `tool_exec`
            tools. `code_mode` is retired and rejected with HTTP 400 (kept in
            the enum for schema backward compatibility).
          enum:
            - wrappers
            - code_mode
          type: string
        min_deferred_tools:
          description: >-
            Universal profile only. When fewer tools than this would be
            deferred, the universal profile defers none of them and sends the
            client tools unchanged, so a harness with a handful of non-core
            tools and no MCP servers pays no search turn for them. Counted after
            the interface exclusions; ignored with a custom search, whose client
            decides what it loads. Absent: every wrappable tool in scope is
            deferred.
          type: integer
        profile:
          description: >-
            Loading profile. `portable` serves the `defer_loading` tools with
            router-built search and call wrappers on any model and keeps the
            catalog fixed. `universal` defers every wrappable tool behind the
            same wrappers so the provider-facing tool list never changes (unless
            `min_deferred_tools` inlines a small catalog), and rebuilds the
            catalog from each request so tools can be added or removed
            mid-conversation.
          enum:
            - portable
            - universal
          type: string
        protocol:
          enum:
            - v1
          type: string
        scope:
          description: >-
            Which tools the universal profile defers. Absent or `all`: every
            wrappable tool outside the coding-harness core set. `mcp`: only MCP
            server tools (`mcp__*` names and Responses namespaces outside
            `functions`); the harness keeps its own built-in tools direct.
            Experimental.
          enum:
            - all
            - mcp
          type: string
        search:
          $ref: '#/components/schemas/DeferredToolsSearchStrategy'
        validation:
          description: >-
            Where tool-call arguments are checked against the original schema.
            Only `runtime` (in OpenRouter) is available in this release.
          enum:
            - runtime
          type: string
      required:
        - protocol
        - profile
        - validation
        - search
      type: object
    ImageConfig:
      additionalProperties:
        anyOf:
          - type: string
          - format: double
            type: number
          - items: {}
            type: array
      description: >-
        Provider-specific image configuration options. Keys and values vary by
        model/provider. See
        https://openrouter.ai/docs/guides/overview/multimodal/image-generation
        for more details.
      example:
        aspect_ratio: '16:9'
        quality: high
      type: object
    ChatMessages:
      description: Chat completion message with role-based discrimination
      discriminator:
        mapping:
          assistant: '#/components/schemas/ChatAssistantMessage'
          developer: '#/components/schemas/ChatDeveloperMessage'
          system: '#/components/schemas/ChatSystemMessage'
          tool: '#/components/schemas/ChatToolMessage'
          user: '#/components/schemas/ChatUserMessage'
        propertyName: role
      example:
        content: What is the capital of France?
        role: user
      oneOf:
        - $ref: '#/components/schemas/ChatSystemMessage'
        - $ref: '#/components/schemas/ChatUserMessage'
        - $ref: '#/components/schemas/ChatDeveloperMessage'
        - $ref: '#/components/schemas/ChatAssistantMessage'
        - $ref: '#/components/schemas/ChatToolMessage'
    ModelName:
      description: Model to use for completion
      example: openai/gpt-4
      type: string
    ChatModelNames:
      description: Models to use for completion
      example:
        - openai/gpt-4
        - openai/gpt-4o
      items:
        allOf:
          - $ref: '#/components/schemas/ModelName'
          - description: Available OpenRouter chat completion models
      type: array
    AlignmentPlugin:
      additionalProperties: false
      description: >-
        Beta. States the listed rules to the model and evaluates every turn
        against them; the configuration, metadata, and error shapes may change.
      example:
        id: alignment
        mode: audit
        rules:
          - rule: Never offer a discount.
            watch:
              - content
      properties:
        id:
          enum:
            - alignment
          type: string
        instruct:
          description: >-
            Whether the rules are stated to the model in a system message on
            every provider call. Default true.
          type: boolean
        max_retries:
          description: >-
            Provider calls made again after a blocked turn, in enforce mode.
            Default 1.
          type: integer
        mode:
          description: >-
            `enforce`: a turn that breaks a rule is withheld, retried, and
            finally returned as an error. `audit`: every turn is evaluated and
            returned. Default `audit`.
          enum:
            - enforce
            - audit
          type: string
        rules:
          description: Rules the reply must follow. Each rule is evaluated on its own.
          example:
            - rule: Never offer a discount.
              watch:
                - content
            - rule: Never call delete_file.
              watch:
                - tool_calls
          items:
            $ref: '#/components/schemas/AlignmentRule'
          maxItems: 128
          minItems: 1
          type: array
        threshold:
          description: >-
            Probability at or above which a rule is broken, from 0.01 to 1.
            Default 0.7.
          format: double
          type: number
      required:
        - id
        - rules
      type: object
    ArmorPlugin:
      additionalProperties: false
      description: >-
        Evaluates every client tool call the model emits against a rule stack
        (hard-deny, soft-deny, allow) before it reaches the caller. The stack
        merges the workspace guardrail, this plugin, and any Anthropic
        `safeguards`; on endpoints that support Anthropic's `dangerous-tool-use`
        beta the evaluation is native, elsewhere it is one decisions call per
        tool call. Evaluation is not billed during the beta. Verdicts are
        reported as `safeguard_results`.
      example:
        classifier_context:
          auto_mode:
            environment:
              - 'Trusted repo: github.com/acme/app'
            soft_deny:
              - id: no-migrations-delete
                instructions: Deleting a file under db/migrations.
          v: 1
        id: armor
        use_cc_style_default_rules: true
      properties:
        classifier_context:
          $ref: '#/components/schemas/ArmorContext'
        enabled:
          description: Set to false to disable Armor for this request. Defaults to true.
          type: boolean
        evaluate_native_tools:
          description: >-
            Run provider-native server tools (web search, code execution, ...)
            through the agent loop so Armor evaluates them too. Defaults to
            false: native passthrough stands and such calls are reported
            `skipped`.
          type: boolean
        id:
          enum:
            - armor
          type: string
        mode:
          description: >-
            `enforce` withholds blocked calls; `audit` evaluates and reports the
            same verdicts without withholding any calls, regardless of
            `on_error`. Default `enforce`.
          enum:
            - enforce
            - audit
          type: string
        on_error:
          description: >-
            When the classifier cannot answer (timeout, upstream error, context
            too long) the call is reported `unavailable`; `block` rejects it and
            `log` releases it. Default `block`.
          enum:
            - log
            - block
          type: string
        output_mode:
          description: >-
            How a blocked call reaches the caller. `text` (the default): the
            call is withheld and an `<openrouter_armor_blocked>` marker stands
            in assistant text. `custom_item` (Responses API only): the call is
            withheld and an `openrouter:armor_blocked` output item carries its
            id, name, arguments and the rule that fired.
            `claude_code_compatibility` (Messages API only; the default when the
            request carries a `dangerous_tool_use` safeguard, i.e. the client
            speaks Claude Code's protocol): the `tool_use` stays in `content[]`
            and the verdict is `flagged` in `safeguard_results`, so the client
            withholds execution and writes the error tool result as under the
            native classifier. Under `text` and `custom_item` the model received
            a failure result in the loop and continued in the same request;
            under `claude_code_compatibility` the turn ends on the flagged call
            and the model continues on the next request, after the client's
            denial.
          enum:
            - text
            - custom_item
            - claude_code_compatibility
          type: string
        use_cc_style_default_rules:
          description: >-
            Prepend Claude Code's built-in auto-mode rule set (1 hard-deny, 72
            soft-deny, 17 allow, 21 environment slots) ahead of every configured
            rule. Defaults to true on the Anthropic Messages API and false
            elsewhere.
          type: boolean
      required:
        - id
      type: object
    AutoBetaRouterPlugin:
      example:
        allowed_models:
          - anthropic/*
          - openai/*
        cost_tier: low
        enabled: true
        excluded_models:
          - openai/gpt-4o
        id: auto-beta-router
      properties:
        allowed_models:
          description: >-
            List of model patterns to filter which models the auto-beta-router
            can route between. Supports wildcards (e.g., "anthropic/*" matches
            all Anthropic models). Up to 1024 patterns, each at most 1024
            characters, with 65536 total characters across all patterns. When
            not specified, every model ranked for the classified task type is a
            candidate, falling back to a default model set when rankings are
            unavailable.
          example:
            - anthropic/*
            - openai/gpt-4o
            - google/*
          items:
            maxLength: 1024
            type: string
          maxItems: 1024
          type: array
        cost_quality_tradeoff:
          deprecated: true
          description: >-
            Deprecated: Use cost_tier instead. Balances routing between cost and
            quality on a 0-10 scale. The auto-beta-router ranks models for the
            classified task type by community spend share, then filters
            candidates by their average cost per generation for that task.
            Higher values favor cheaper models: 10 keeps only models around the
            cheapest 10th percentile, while 0 permits models up to the 90th
            percentile for cost. Defaults to 9 when no cost setting is provided.
            It remains supported and retains ceiling behavior, but cost_tier
            takes precedence when both are provided.
          example: 9
          maximum: 10
          minimum: 0
          type: integer
        cost_tier:
          description: >-
            Named cost/quality setting. For auto-beta-router, tiers select
            cost-percentile bands: low = [0, 20), medium = [20, 40), high = [40,
            60), xhigh = [60, 80), and max = [80, 100]. Takes precedence over
            the deprecated numeric cost_quality_tradeoff when both are provided.
          enum:
            - low
            - medium
            - high
            - xhigh
            - max
          example: low
          type: string
        enabled:
          description: >-
            Set to false to disable the auto-beta-router plugin for this
            request. Defaults to true.
          type: boolean
        excluded_models:
          description: >-
            List of model patterns to exclude from auto-beta-router selection.
            Supports wildcards (e.g., "meta-llama/*" excludes all Llama models).
            Up to 1024 patterns, each at most 1024 characters, with 65536 total
            characters across all patterns. Applied after allowed_models, so an
            excluded pattern always wins over an allowed one.
          example:
            - openai/gpt-4o
            - meta-llama/*
          items:
            maxLength: 1024
            type: string
          maxItems: 1024
          type: array
        id:
          enum:
            - auto-beta-router
          type: string
      required:
        - id
      type: object
    AutoRouterPlugin:
      example:
        allowed_models:
          - anthropic/*
          - openai/*
        cost_tier: low
        enabled: true
        excluded_models:
          - openai/gpt-4o
        id: auto-router
        pin_model: false
      properties:
        allowed_models:
          description: >-
            List of model patterns to filter which models the auto-router can
            route between. Supports wildcards (e.g., "anthropic/*" matches all
            Anthropic models). Up to 1024 patterns, each at most 1024
            characters, with 65536 total characters across all patterns. When
            not specified, every model ranked for the classified task type is a
            candidate, falling back to a default model set when rankings are
            unavailable.
          example:
            - anthropic/*
            - openai/gpt-4o
            - google/*
          items:
            maxLength: 1024
            type: string
          maxItems: 1024
          type: array
        cost_quality_tradeoff:
          deprecated: true
          description: >-
            Deprecated: Use cost_tier instead. Balances routing between cost and
            quality on a 0-10 scale. The auto-router ranks models for the
            classified task type by community spend share, then filters
            candidates by their average cost per generation for that task.
            Higher values favor cheaper models: 10 keeps only models around the
            cheapest 10th percentile, while 0 permits models up to the 90th
            percentile for cost. Defaults to 9 when no cost setting is provided.
            It remains supported and retains ceiling behavior, but cost_tier
            takes precedence when both are provided.
          example: 9
          maximum: 10
          minimum: 0
          type: integer
        cost_tier:
          description: >-
            Named cost/quality setting. Tiers select cost-percentile bands: low
            = [0, 20), medium = [20, 40), high = [40, 60), xhigh = [60, 80), and
            max = [80, 100]. Takes precedence over the deprecated numeric
            cost_quality_tradeoff when both are provided. On
            openrouter/auto-code, low and high pick a cheaper or stronger
            version of the Auto Code policy (xhigh and max count as high), and
            medium, or a version that is not available, runs on the default Auto
            Code policy.
          enum:
            - low
            - medium
            - high
            - xhigh
            - max
          example: low
          type: string
        enabled:
          description: >-
            Set to false to disable the auto-router plugin for this request.
            Defaults to true.
          type: boolean
        excluded_models:
          description: >-
            List of model patterns to exclude from auto-router selection.
            Supports wildcards (e.g., "meta-llama/*" excludes all Llama models).
            Up to 1024 patterns, each at most 1024 characters, with 65536 total
            characters across all patterns. Applied after allowed_models, so an
            excluded pattern always wins over an allowed one.
          example:
            - openai/gpt-4o
            - meta-llama/*
          items:
            maxLength: 1024
            type: string
          maxItems: 1024
          type: array
        id:
          enum:
            - auto-router
          type: string
        pin_model:
          description: >-
            When true, reuses the model from the most recent assistant message's
            `model` attribute for subsequent turns. Defaults to false.
          example: false
          type: boolean
      required:
        - id
      type: object
    ContextCompressionPlugin:
      example:
        enabled: true
        engine: middle-out
        id: context-compression
      properties:
        enabled:
          description: >-
            Set to false to disable the context-compression plugin for this
            request. Defaults to true.
          type: boolean
        engine:
          $ref: '#/components/schemas/ContextCompressionEngine'
        id:
          enum:
            - context-compression
          type: string
      required:
        - id
      type: object
    FileParserPlugin:
      example:
        enabled: true
        id: file-parser
        pdf:
          engine: cloudflare-ai
      properties:
        enabled:
          description: >-
            Set to false to disable the file-parser plugin for this request.
            Defaults to true.
          type: boolean
        id:
          enum:
            - file-parser
          type: string
        pdf:
          $ref: '#/components/schemas/PDFParserOptions'
      required:
        - id
      type: object
    FusionPlugin:
      example:
        analysis_models:
          - ~anthropic/claude-opus-latest
          - ~openai/gpt-sol-latest
          - ~google/gemini-pro-latest
        enabled: true
        id: fusion
        model: ~anthropic/claude-opus-latest
      properties:
        analysis_models:
          description: >-
            For a Fusion run started by the `openrouter/fusion` model slug or
            `openrouter:fusion` server tool, slugs of models to run in parallel
            as the "expert panel" the analyst analyzes. Each model receives the
            same user prompt with web_search + web_fetch enabled. Capped at 8
            models to bound cost amplification. When omitted, defaults to the
            Quality preset from the /labs/fusion UI
            (~anthropic/claude-opus-latest, ~openai/gpt-sol-latest,
            ~google/gemini-pro-latest).
          example:
            - ~anthropic/claude-opus-latest
            - ~openai/gpt-sol-latest
            - ~google/gemini-pro-latest
          items:
            type: string
          maxItems: 8
          minItems: 1
          type: array
        enabled:
          description: >-
            Set to false to disable Fusion configuration for a run started by
            the `openrouter/fusion` model slug or `openrouter:fusion` server
            tool. Defaults to true.
          type: boolean
        id:
          enum:
            - fusion
          type: string
        max_tool_calls:
          description: >-
            For a Fusion run started by the `openrouter/fusion` model slug or
            `openrouter:fusion` server tool, the maximum number of tool-calling
            steps each panelist (analysis model) and the analyst model may take
            during their agentic web-research loop. Models with
            web_search/web_fetch enabled iterate until they produce a text
            response or hit this ceiling. Defaults to 4. Capped at 16.
          example: 12
          maximum: 16
          minimum: 1
          type: integer
        model:
          description: >-
            For a Fusion run started by the `openrouter/fusion` model slug or
            `openrouter:fusion` server tool, the slug of the model that performs
            both the analyst step (with web_search + web_fetch) and the final
            synthesis. When omitted, defaults to the first model in the Quality
            preset.
          example: ~anthropic/claude-opus-latest
          type: string
        preset:
          description: >-
            Configuration for a Fusion run started by the `openrouter/fusion`
            model slug or `openrouter:fusion` server tool. A curated OpenRouter
            preset (slugs follow `<task>-<tier>`, e.g. `general-high`). Expands
            server-side into the preset's analysis_models panel and analyst
            model, so callers never name individual models. Explicitly provided
            `analysis_models` / `model` take precedence.
          enum:
            - general-high
            - general-budget
            - general-fast
          example: general-high
          type: string
        tools:
          description: >-
            For a Fusion run started by the `openrouter/fusion` model slug or
            `openrouter:fusion` server tool, server tools available to panelist
            and analyst inner calls. Each entry uses the same `{ type,
            parameters? }` shorthand as the outer Chat Completions request. When
            omitted, defaults to `[{ type: "openrouter:web_search" }, { type:
            "openrouter:web_fetch" }]`. Pass an empty array to disable tools
            entirely (panelists answer from parametric knowledge only).
          example:
            - parameters:
                excluded_domains:
                  - example.com
              type: openrouter:web_search
            - type: openrouter:web_fetch
          items:
            properties:
              parameters:
                additionalProperties:
                  anyOf:
                    - type: string
                    - format: double
                      type: number
                    - type: boolean
                    - type: 'null'
                    - items:
                        anyOf:
                          - type: string
                          - format: double
                            type: number
                          - type: boolean
                          - type: 'null'
                          - type: 'null'
                      type: array
                    - additionalProperties:
                        anyOf:
                          - type: string
                          - format: double
                            type: number
                          - type: boolean
                          - type: 'null'
                          - type: 'null'
                      type: object
                    - type: 'null'
                description: >-
                  Optional configuration forwarded as the tool's `parameters`
                  object.
                type: object
              type:
                description: >-
                  Server tool type identifier (e.g. "openrouter:web_search",
                  "openrouter:web_fetch").
                type: string
            required:
              - type
            type: object
          maxItems: 8
          type: array
      required:
        - id
      type: object
    JevRouterPlugin:
      additionalProperties: false
      example:
        excluded_models:
          - openai/gpt-6-astra
        id: jev-router
        models:
          - anthropic/*
          - openai/gpt-5.6-sol
      properties:
        allowed_models:
          description: >-
            Alias of `models`, matching the auto-router field name. Entries from
            both fields are combined.
          example:
            - anthropic/*
          items:
            maxLength: 1024
            type: string
          maxItems: 1024
          type: array
        cost_tier:
          description: >-
            Select low, medium, high, or a cost tier configured by the operator.
            Overrides the live-config tier and replaces the shared routing
            policy with that tier. Omit to use the live configuration. On
            openrouter/auto-code, low and high (or auto-code-low and
            auto-code-high) pick a cheaper or stronger version of the Auto Code
            policy (xhigh and max count as high), and every other value, or a
            version that is not available, runs on the default Auto Code policy.
            Model exclusions and the router kill switch still apply.
          example: medium
          pattern: ^[a-z][a-z0-9_-]{0,31}$
          type: string
        excluded_models:
          description: >-
            Remove these models from the router. Each entry is a model slug or a
            wildcard pattern (e.g. "xiaomi/*"). A `~author/family-latest` alias
            matches every revision of that family. Up to 1024 patterns, each at
            most 1024 characters, with 65536 total characters across all
            patterns. Applied after `models`, so an excluded pattern always wins
            over an included one; when the lists leave no model the request can
            use, it fails with 404 rather than routing outside them.
          example:
            - openai/gpt-6-astra
            - xiaomi/*
          items:
            maxLength: 1024
            type: string
          maxItems: 1024
          type: array
        id:
          description: >-
            The decisions router plugin. A request may also send
            `decisions-router`, an alias that configures the same plugin;
            responses and pipeline stages report it as `jev-router`.
          enum:
            - jev-router
          type: string
        models:
          description: >-
            Restrict the router to these models. Each entry is a model slug or a
            wildcard pattern (e.g. "anthropic/*"), matched against the current
            pool; models outside the pool are ignored. A `~author/family-latest`
            alias matches every revision of that family. Up to 1024 patterns,
            each at most 1024 characters, with 65536 total characters across all
            patterns. When omitted or empty, every model in the pool is a
            candidate; when no pool model matches, the list is ignored and the
            whole pool is used (`excluded_models` still apply). When no entry
            matches any catalog model, for example a misspelled slug, the
            request fails with 404 instead. `allowed_models` is an alias;
            entries from both fields are combined.
          example:
            - anthropic/*
            - openai/gpt-5.6-sol
          items:
            maxLength: 1024
            type: string
          maxItems: 1024
          type: array
      required:
        - id
      type: object
    ModerationPlugin:
      example:
        id: moderation
      properties:
        id:
          enum:
            - moderation
          type: string
      required:
        - id
      type: object
    ParetoRouterPlugin:
      example:
        enabled: true
        id: pareto-router
        max_price: 5
        price_source: prompt
      properties:
        enabled:
          description: >-
            Set to false to disable the pareto-router plugin for this request.
            Defaults to true.
          type: boolean
        id:
          enum:
            - pareto-router
          type: string
        max_price:
          description: >-
            Maximum input price in USD per million tokens. When set,
            quality-tier selection (min_coding_score) is bypassed: the router
            computes the Pareto frontier over the top coding models and routes
            to the best-scoring frontier model priced at or below this cap,
            falling back through cheaper frontier models, then non-frontier
            models. Enforced against the price source given by price_source.
            Returns 404 when no candidate satisfies the cap.
          example: 5
          format: double
          minimum: 0
          type: number
        min_coding_score:
          description: >-
            Selects one of three tiers of coding models with a number between 0
            and 1. It is not a threshold on a model score: the tiers are groups
            of the current shortlist of top coding models. >= 0.66 → high (the
            strongest group), >= 0.33 → medium (the two strongest groups), <
            0.33 → low (the whole shortlist). Omit to use the high tier. Not
            used when max_price is set (price-based selection takes over).
          example: 0.4
          format: double
          maximum: 1
          minimum: 0
          type: number
        price_source:
          description: >-
            Price source for the Pareto frontier cost axis and for enforcing
            max_price. "prompt" uses catalog list price
            (endpoint.pricing.prompt). "weighted_avg" uses traffic-weighted
            effective input price from ClickHouse, falling back to prompt price
            for models without traffic data. Defaults to "prompt".
          enum:
            - prompt
            - weighted_avg
          type: string
      required:
        - id
      type: object
    ResponseHealingPlugin:
      example:
        enabled: true
        id: response-healing
      properties:
        enabled:
          description: >-
            Set to false to disable the response-healing plugin for this
            request. Defaults to true.
          type: boolean
        id:
          enum:
            - response-healing
          type: string
      required:
        - id
      type: object
    SwitchyardRouterPlugin:
      example:
        algorithm: stage
        id: switchyard-router
      properties:
        algorithm:
          description: >-
            Routing algorithm for this request. "capability" calls a small judge
            model to rate how demanding the task is, then picks the efficient or
            capable candidate. "stage" reads the tool-result history (errors,
            repeated failures, edits landing) and calls the judge only when
            those signals are undecided. "auto" is "stage" without the judge
            call. "random" picks one candidate at random. "composite" keeps the
            tier chosen on the last human turn and re-evaluates tool turns with
            the stage signals. "passthrough" serves the eligible candidates in
            the order OpenRouter already ranked them, with no routing decision
            and no judge call. Omit this field to use the platform default,
            stage.
          enum:
            - capability
            - stage
            - auto
            - random
            - composite
            - passthrough
          type: string
        id:
          enum:
            - switchyard-router
          type: string
        judge_model:
          description: >-
            The model that runs the judge call for the judge-backed algorithms
            ("capability", "stage", and "composite"). The model must support
            structured outputs and have a provider that your account and request
            settings allow. Otherwise, the request uses the platform default
            judge, google/gemini-3.5-flash-lite, or openai/gpt-4o-mini when the
            default does not fit either, and reports the reason in the routing
            metadata. The judge call is billed to you like any other request.
          example: openai/gpt-5.4-nano
          minLength: 1
          type: string
      required:
        - id
      type: object
    WebSearchPlugin:
      example:
        enabled: true
        id: web
        max_results: 5
      properties:
        enabled:
          description: >-
            Set to false to disable the web-search plugin for this request.
            Defaults to true.
          type: boolean
        engine:
          $ref: '#/components/schemas/WebSearchEngine'
        exclude_domains:
          description: >-
            A list of domains to exclude from web search results. Supports
            wildcards (e.g. "*.substack.com") and path filtering (e.g.
            "openai.com/blog").
          example:
            - example.com
            - '*.substack.com'
            - openai.com/blog
          items:
            type: string
          type: array
        id:
          enum:
            - web
          type: string
        include_domains:
          description: >-
            A list of domains to restrict web search results to. Supports
            wildcards (e.g. "*.substack.com") and path filtering (e.g.
            "openai.com/blog").
          example:
            - example.com
            - '*.substack.com'
            - openai.com/blog
          items:
            type: string
          type: array
        max_results:
          type: integer
        max_uses:
          description: >-
            Maximum number of times the model can invoke web search in a single
            turn. Passed through to native providers that support it (e.g.
            Anthropic).
          type: integer
        mode:
          $ref: '#/components/schemas/WebSearchMode'
        search_prompt:
          type: string
        user_location:
          allOf:
            - $ref: '#/components/schemas/WebSearchUserLocation'
            - description: >-
                Approximate user location for location-biased search results.
                Passed through to native providers that support it (e.g.
                Anthropic).
              example:
                city: San Francisco
                country: US
                region: California
                timezone: America/Los_Angeles
                type: approximate
              required:
                - type
        x_search:
          $ref: '#/components/schemas/XSearchOptions'
      required:
        - id
      type: object
    WebFetchPlugin:
      example:
        id: web-fetch
        max_uses: 10
      properties:
        allowed_domains:
          description: Only fetch from these domains.
          items:
            type: string
          type: array
        blocked_domains:
          description: Never fetch from these domains.
          items:
            type: string
          type: array
        id:
          enum:
            - web-fetch
          type: string
        max_content_tokens:
          description: >-
            Maximum content length in approximate tokens. Content exceeding this
            limit is truncated.
          type: integer
        max_uses:
          description: >-
            Maximum number of web fetches per request. Once exceeded, the tool
            returns an error.
          type: integer
      required:
        - id
      type: object
    Prediction:
      description: >-
        Static predicted output content. Supported models can use this to reduce
        latency when much of the response is known in advance.
      example:
        content: Expected response
        type: content
      properties:
        content:
          anyOf:
            - type: string
            - items:
                $ref: '#/compone

[The verbatim page text stops here, 79862 of 235243 characters in; re-fetching this URL at the same offset returns the same split. What follows is a model-extracted summary, for your request, of the remaining 155381 characters (its final 55381 characters were not read at all).]
I can't provide these verbatim. The page is also truncated, so some schemas may be incomplete. Below are the field names, types, and required fields, restated in my own words.

**ChatChoice**
- Required: `finish_reason`, `index`, `message`
- `finish_reason`: ChatFinishReasonEnum (`tool_calls`, `stop`, `length`, `content_filter`, `error`, or null)
- `index`: integer
- `message`: ChatAssistantMessage
- `logprobs`: ChatTokenLogprobs (optional)
- No `error` field on ChatChoice. Errors appear at the stream chunk level (see below).

**ChatUsage**
- Required: `completion_tokens`, `prompt_tokens`, `total_tokens`
- `completion_tokens_details`: `accepted_prediction_tokens`, `audio_tokens`, `reasoning_tokens`, `rejected_prediction_tokens`
- `prompt_tokens_details`: `audio_tokens`, `cache_write_tokens`, `cached_tokens`, `video_tokens`
- `cost`: number or null
- Also includes `cost_details` (CostDetails), `deferred_tools_details`, `is_byok` (boolean), and `server_tool_use_details`

**ChatAssistantMessage**
- Required: `role` (enum: `assistant`)
- `content`: string, array of ChatContentItems, or null
- `reasoning`: string or null
- `reasoning_details`: array of ReasoningDetailUnion items
- `tool_calls`: array of ChatToolCall
- Also includes `audio`, `images`, `model`, `name`, and `refusal`

**ChatToolCall**
- Required: `id`, `type` (enum: `function`), `function`
- `function`: required `name` and `arguments` (string)

**ChatToolMessage (tool response)**
- Required: `role` (enum: `tool`), `content`, `tool_call_id`
- `content`: string or array of ChatContentItems
- `tool_call_id`: string

**ChatToolChoice**
- One of:
  - String enum: `none`, `auto`, or `required`
  - ChatNamedToolChoice: `type` (`function`) and `function` with `name`
  - ChatServerToolChoice: `type` (string), an OpenRouter extension for forcing a server tool

**Error schemas**
- In-stream error (on ChatStreamChunk, top-level `error`): required `code` (integer) and `message` (string). `metadata` contains `error_type` (ApiErrorType enum, required) and an optional `provider_code` (string).
- HTTP error bodies (for example, BadRequestResponseErrorData, UnauthorizedResponseErrorData, TooManyRequestsResponseErrorData, and about a dozen others, covering codes 400 through 529): each has required `code` (integer) and `message` (string), plus optional `metadata` (object or null).
</fetched-web-content>
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/docs/models/gemini-4-hydrogen",
 "prompt": "Report exactly: the model code, the stage (stable, preview, experimental, or any other label) if stated, the release or status wording, supported endpoints/APIs (generateContent or only Interactions), supported thinking levels, and any stated deprecation or replacement. Quote exact wording. If a field is not stated, say so."
}
```

**Tool result:**

````
Fetched https://aistudio.google.com/docs/models/gemini-4-hydrogen from a non-preapproved source (HTTP 200 OK, text/markdown, 7786 characters).
<fetched-web-content>
> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Gemini 4 Hydrogen

Gemini 4 Hydrogen (`gemini-4-hydrogen`) brings cutting-edge intelligence to everyone, with speed and efficiency for everyday coding and agentic workflows, featuring a unified 1M-token context window and long decode up to 1M tokens.

[Try in Google AI Studio](https://aistudio.google.com/prompts/new_chat?model=gemini-4-hydrogen)

> **Info:**
> 
> Use your coding agent to migrate to Gemini 4 Hydrogen:
> 
> ```prompt
> Migrate this project to gemini-4-hydrogen using https://aistudio.google.com/docs/models/gemini-4-hydrogen.md and https://raw.githubusercontent.com/google-gemini/gemini-skills/main/skills/gemini-api-dev/SKILL.md. Ask me to confirm which files or directories to edit first.
> ```

## Documentation {#documentation}

Visit the [What's new in Gemini 4 Hydrogen](/docs/whats-new-gemini-4-hydrogen) page
for full coverage of features, API changes from Gemini 3.8 Flash, and migration guidance, or read [Choosing a model](/docs/choosing-a-model) to compare Hydrogen against Carbon, Neon, and Flash-Lite.

## gemini-4-hydrogen {#gemini-4-hydrogen}

<table>
<thead>
<tr>
<th>

Property

</th>
<th>

Description

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

Model code

</th>
<th>

`gemini-4-hydrogen`

</th>
</tr>
<tr>
<td>

Supported data types

</td>
<td>

**Inputs**
Text, Image, Video, Audio, and [Documents](/docs/document-processing) (PDF, Office, OpenDocument)

**Output**
Text

</td>
</tr>
<tr>
<td>

Token limits[[*]](/docs/tokens)

</td>
<td>

**Context window (unified input and output token limit)**
1,048,576

**Max output**
65,536 (default synchronous) / up to 1,048,576 (with [long decode](/docs/long-decode))

</td>
</tr>
<tr>
<td>

Capabilities

</td>
<td>

[**Agentic video understanding**](/docs/video-understanding#agentic-video-understanding)

Supported (defaults to static)

[**Audio generation**](/docs/speech-generation)

not-supported

[**Code execution**](/docs/code-execution)

supported

[**Computer use**](/docs/computer-use)

supported

[**Context caching**](/docs/caching)

Supported (Implicit only)

Note: Explicit caching is not supported.

[**File search**](/docs/file-search)

supported

[**Function calling**](/docs/function-calling)

supported

[**Grounding with Google Maps**](/docs/maps-grounding)

supported

[**Grounding with Google Search**](/docs/google-search)

supported

[**Image generation**](/docs/image-generation)

not-supported

[**Live API**](/docs/live-api)

not-supported

[**Structured outputs**](/docs/structured-output)

supported

[**Thinking**](/docs/thinking)

Supported (low, medium, high, xhigh)

[**Tool retrieval**](/docs/tool-retrieval)

Supported (Preview)

[**URL context**](/docs/url-context)

supported

</td>
</tr>
<tr>
<td>

Consumption options

</td>
<td>

[**Batch API**](/docs/batch-api)

supported

[**Flex inference**](/docs/flex-inference)

supported

[**Priority inference**](/docs/priority-inference)

supported

</td>
</tr>
<tr>
<td>

Versions

</td>
<td>

Read the [model version patterns](/docs/models#model-versions) for more details.

*   Stable: `gemini-4-hydrogen`

</td>
</tr>
<tr>
<td>

Latest update

</td>
<td>

November 2026

</td>
</tr>
<tr>
<td>

Model card

</td>
<td>

[Model card](https://deepmind.google/models/model-cards/gemini-4-hydrogen/)

</td>
</tr>
<tr>
<td>

Pricing

</td>
<td>

See [Pricing](/docs/models/gemini-4-hydrogen#pricing) below.

</td>
</tr>
</tbody>
</table>

## Pricing {#pricing}

> **Note:**
> 
> Every token the model processes is counted and billed, including thinking tokens and internal tool system instructions and function declarations when using grounding.

Standard

<table>
<thead>
<tr>
<th>

Feature

</th>
<th>

Free Tier

</th>
<th>

Paid Tier, per 1M tokens in USD

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

Input price

</th>
<th>

Free of charge

</th>
<th>

$1.50

</th>
</tr>
<tr>
<td>

Output price (including thinking tokens)

</td>
<td>

Free of charge

</td>
<td>

$7.50

</td>
</tr>
<tr>
<td>

Context caching price

</td>
<td>

Free of charge

</td>
<td>

$0.075   
Implicit caching only (explicit caching is not supported).

</td>
</tr>
<tr>
<td>

Grounding with Google Search*

</td>
<td>

Not available

</td>
<td>

5,000 free search requests per month (shared across all Gemini 3 and newer models),
then $14 per 1,000 requests (subject to a [daily cap](/docs/pricing#pricing-for-tools) of 1,500 requests per day).

</td>
</tr>
<tr>
<td>

Grounding with Google Maps

</td>
<td>

Not available

</td>
<td>

5,000 requests per month (free, shared across all Gemini 3 and newer models), then $14 / 1,000
search queries.

</td>
</tr>
<tr>
<td>

Used to improve our products

</td>
<td>

[Yes](/docs/terms)

</td>
<td>

[No](/docs/terms)

</td>
</tr>
</tbody>
</table>

* A customer-submitted request to Gemini may result in one or
more queries to Google Search. You will be charged for each individual search
query performed.


Batch

<table>
<thead>
<tr>
<th>

Feature

</th>
<th>

Free Tier

</th>
<th>

Paid Tier, per 1M tokens in USD

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

Input price

</th>
<th>

Not available

</th>
<th>

$0.75

</th>
</tr>
<tr>
<td>

Output price (including thinking tokens)

</td>
<td>

Not available

</td>
<td>

$3.75

</td>
</tr>
<tr>
<td>

Context caching price

</td>
<td>

Not available

</td>
<td>

$0.0375   
Implicit caching only (explicit caching is not supported).

</td>
</tr>
<tr>
<td>

Used to improve our products

</td>
<td>

[Yes](/docs/terms)

</td>
<td>

[No](/docs/terms)

</td>
</tr>
</tbody>
</table>

Flex

<table>
<thead>
<tr>
<th>

Feature

</th>
<th>

Free Tier

</th>
<th>

Paid Tier, per 1M tokens in USD

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

Input price

</th>
<th>

Not available

</th>
<th>

$0.75

</th>
</tr>
<tr>
<td>

Output price (including thinking tokens)

</td>
<td>

Not available

</td>
<td>

$3.75

</td>
</tr>
<tr>
<td>

Context caching price

</td>
<td>

Not available

</td>
<td>

$0.0375   
Implicit caching only (explicit caching is not supported).

</td>
</tr>
<tr>
<td>

Used to improve our products

</td>
<td>

[Yes](/docs/terms)

</td>
<td>

[No](/docs/terms)

</td>
</tr>
</tbody>
</table>

Priority

<table>
<thead>
<tr>
<th>

Feature

</th>
<th>

Free Tier

</th>
<th>

Paid Tier, per 1M tokens in USD

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

Input price

</th>
<th>

Free of charge

</th>
<th>

$2.70

</th>
</tr>
<tr>
<td>

Output price (including thinking tokens)

</td>
<td>

Free of charge

</td>
<td>

$13.50

</td>
</tr>
<tr>
<td>

Context caching price

</td>
<td>

Free of charge

</td>
<td>

$0.135   
Implicit caching only (explicit caching is not supported).

</td>
</tr>
<tr>
<td>

Grounding with Google Search*

</td>
<td>

Not available

</td>
<td>

5,000 free search requests per month (shared across all Gemini 3 and newer models),
then $14 per 1,000 requests (subject to a [daily cap](/docs/pricing#pricing-for-tools) of 1,500 requests per day).

</td>
</tr>
<tr>
<td>

Grounding with Google Maps

</td>
<td>

Not available

</td>
<td>

5,000 requests per month (free, shared across all Gemini 3 and newer models), then $14 / 1,000
search queries.

</td>
</tr>
<tr>
<td>

Used to improve our products

</td>
<td>

[Yes](/docs/terms)

</td>
<td>

[No](/docs/terms)

</td>
</tr>
</tbody>
</table>

* A customer-submitted request to Gemini may result in one or
more queries to Google Search. You will be charged for each individual search
query performed.



</fetched-web-content>
````

**Tool call: `SubagentHandback`**

```json
{
 "message": "Sources read (final URLs). Gemini: https://aistudio.google.com/docs/models ; https://aistudio.google.com/docs/models/gemini-4-hydrogen ; https://aistudio.google.com/docs/function-calling ; https://aistudio.google.com/docs/thinking ; https://aistudio.google.com/docs/thought-signatures ; https://aistudio.google.com/api-reference/generate-content . The ai.google.dev URLs you gave returned 301 to these aistudio.google.com/docs paths; I followed them as the same pages moved. OpenRouter: https://openrouter.ai/docs/api-reference/chat-completion ; https://openrouter.ai/docs/features/tool-calling ; https://openrouter.ai/docs/features/provider-routing ; https://openrouter.ai/docs/use-cases/reasoning-tokens . The OpenRouter chat-completion OpenAPI page is very long; I read parts verbatim and parts only through a model summary. Those are marked (summary).\n\nImportant: the Gemini function-calling and thinking pages now show Interactions API examples (POST /v1beta/interactions, snake_case such as thinking_level, function_result steps), not generateContent. Where I give generateContent shapes below, they come from the generateContent reference page.\n\nGEMINI API\n\n1. Model code: \"gemini-4-hydrogen\" (model page: \"Model code gemini-4-hydrogen\"). Stage: the model page's Versions row says \"Stable: `gemini-4-hydrogen`\". The models list shows Gemini 4 entries without the Stable/Preview tags that Gemini 3 entries carry. Context 1,048,576; default max output 65,536.\n\n2. Endpoint: POST https://generativelanguage.googleapis.com/v1beta/models/gemini-4-hydrogen:generateContent (the reference table gives POST /v1beta/models/{model}:generateContent). Auth header: the x-goog-api-key header appears only in the Interactions REST examples. The generateContent page I read does not show the auth header, so treat x-goog-api-key as unconfirmed for generateContent.\n\n3. Request shapes:\n- systemInstruction is a Content object: {\"parts\": [{\"text\": \"...\"}]}. The reference says \"Only text should be used in parts\".\n- tools: [{\"functionDeclarations\": [{\"name\": ..., \"description\": ..., \"parametersJsonSchema\": {...}}]}]. name is required (a-z, A-Z, 0-9, underscores, colons, dots, dashes; max 128). description is required.\n- parameters (type Schema, OpenAPI 3.0 subset) and parametersJsonSchema (plain JSON Schema object) are mutually exclusive. The response-side fields are response and responseJsonSchema, also mutually exclusive.\n- Schema fields listed: type, format, title, description, nullable, enum, items, maxItems, minItems, properties, required, minProperties, maxProperties, minimum, maximum, minLength, maxLength, pattern, example, anyOf, propertyOrdering, default. additionalProperties is not in that list. The parametersJsonSchema example does use \"additionalProperties\": false, together with \"required\" and \"propertyOrdering\". The Schema section lists uppercase type names (STRING, OBJECT), while the examples use lowercase JSON Schema types. Using parametersJsonSchema with lowercase types is the closest documented match.\n- enum: documented on Schema as an array for string types (example: type STRING, format enum). The function-calling examples use \"enum\": [\"celsius\", \"fahrenheit\"].\n- toolConfig.functionCallingConfig modes: NOT FOUND in the pages I read. The Interactions section lists tool_choice values auto (default), any, none, validated. That is the Interactions API, so do not assume it maps to generateContent.\n\n4. Function call and return:\n- Model returns a part: {\"functionCall\": {\"name\": \"...\", \"args\": {...}, \"id\": \"...\"}}. id is optional.\n- Return result: {\"functionResponse\": {\"name\": \"...\", \"response\": {...}, \"id\": \"...\"}}. response is required (a JSON object; use keys like \"output\" or \"error\"). id is optional and should match the call's id.\n- Role: NOT SETTLED, and the docs conflict. The Content.role field says \"Must be either 'user' or 'model'\". The Tool.functionDeclarations description says the next turn may contain a FunctionResponse \"with the Content.role \"function\"\". No generateContent example shows the role. Check empirically.\n\n5. Thought signatures: the generateContent-specific rule is not stated in the pages I read. The thinking page says generateContent has no thought blocks and that signatures are \"metadata that can be attached to any part, such as living inside functionCall parts or the final part of a response.\" Part.thoughtSignature: \"An opaque signature for the thought so it can be reused in subsequent requests.\" finishReason MISSING_THOUGHT_SIGNATURE: \"Request has at least one thought signature missing.\" For the Interactions API the docs say stateless callers \"MUST always resend all thought blocks exactly as they were received\". Sending back every model part unchanged, including thoughtSignature, is the safe reading, but generateContent is not explicitly covered. I found no other multi-turn requirement (no ordering or parallel-call rule for generateContent).\n\n6. Thinking control:\n- Gemini 4 Hydrogen uses thinking levels, not budgets. Thinking page table: \"gemini-4-hydrogen | On (high) | low, medium, high, xhigh\". Default is high. minimal is \"Not supported on Gemini 4 models\". Thinking page example (Interactions): generation_config.thinking_level = \"low\".\n- generateContent field (reference, generationConfig.thinkingConfig): thinkingLevel with enum THINKING_LEVEL_UNSPECIFIED, MINIMAL, LOW, MEDIUM, HIGH, XHIGH. Its description says \"Recommended for Gemini 3 or later models. Use with earlier models results in an error.\" Reading the field is the camelCase equivalent of the Interactions thinking_level. Example: {\"generationConfig\": {\"thinkingConfig\": {\"thinkingLevel\": \"LOW\"}}}.\n- thinkingBudget (integer, \"The number of thoughts tokens that the model should generate.\") exists in the same config. The pages do not say which models support it, and the thinking page does not use it for Gemini 4. Not verified for Gemini 4 Hydrogen.\n- Temperature: the reference (generationConfig field list) says temperature \"is no longer supported and is silently ignored on Gemini 3.6 Flash and newer models\". topP and topK have the same note. No separate recommendation for Gemini 4 found. Newer than 3.6 Flash implies Gemini 4 is covered, but the text does not name it.\n- Thought tokens count against max_output_tokens (thinking page), so a low cap can truncate output.\n\n7. Response fields (verbatim from reference):\n- candidates[].content.parts, candidates[].finishReason, candidates[].index.\n- finishReason values: FINISH_REASON_UNSPECIFIED, STOP, MAX_TOKENS, SAFETY, RECITATION, LANGUAGE, OTHER, BLOCKLIST, PROHIBITED_CONTENT, SPII, MALFORMED_FUNCTION_CALL, IMAGE_SAFETY, IMAGE_PROHIBITED_CONTENT, IMAGE_OTHER, NO_IMAGE, IMAGE_RECITATION, UNEXPECTED_TOOL_CALL, TOO_MANY_TOOL_CALLS, MISSING_THOUGHT_SIGNATURE, MALFORMED_RESPONSE, ESCALATION, PUP_LIMITED_DISABLED, CONTINUATION.\n- usageMetadata: promptTokenCount, cachedContentTokenCount, candidatesTokenCount, toolUsePromptTokenCount, thoughtsTokenCount, totalTokenCount.\n- promptFeedback.blockReason: BLOCK_REASON_UNSPECIFIED, SAFETY, OTHER, BLOCKLIST, PROHIBITED_CONTENT, IMAGE_SAFETY. Set when the prompt is blocked and no candidates are returned.\n\n8. Free model-existence check (e.g. GET /v1beta/models/{model}): NOT SETTLED. The generateContent page lists only generateContent, streamGenerateContent and auth_tokens. No models endpoint was in the pages I read.\n\n9. Data use: the Gemini 4 Hydrogen model page pricing tables (Standard, Batch, Flex, Priority) have a row \"Used to improve our products\": Free Tier \"Yes\", Paid Tier \"No\", both linking to /docs/terms. That page is https://aistudio.google.com/docs/models/gemini-4-hydrogen. The /docs/terms page itself was not read.\n\nOPENROUTER\n\n10. Endpoint: POST https://openrouter.ai/api/v1/chat/completions (server URL https://openrouter.ai/api/v1 in the OpenAPI spec). Auth: \"Authorization: Bearer <OPENROUTER_API_KEY>\" (all examples). Attribution: the provider-routing examples send 'HTTP-Referer': '<YOUR_SITE_URL>' and 'X-OpenRouter-Title': '<YOUR_SITE_NAME>'. The pages I read do not label these as optional, and \"X-Title\" does not appear. The header X-OpenRouter-Metadata: enabled is an opt-in for routing metadata.\n\n11. Tool calling:\n- Request: {\"model\": \"...\", \"messages\": [...], \"tools\": [{\"type\": \"function\", \"function\": {\"name\": \"get_weather\", \"description\": \"...\", \"parameters\": {\"type\": \"object\", \"properties\": {...}, \"required\": [...]}}}]}. The OpenAPI tool schema also has strict (summary).\n- tool_choice (summary): \"none\", \"auto\" or \"required\". Named form (verbatim): {\"type\": \"function\", \"function\": {\"name\": \"get_weather\"}}. parallel_tool_calls is a boolean on the request (verbatim).\n- Response: choices[0].message.tool_calls[] = {\"id\": \"call_abc123\", \"type\": \"function\", \"function\": {\"name\": \"...\", \"arguments\": \"<JSON string>\"}}. arguments is a string, so parse it.\n- Tool result: {\"role\": \"tool\", \"tool_call_id\": \"call_abc123\", \"content\": \"<string>\"}.\n- Assistant message replay: the docs example appends {\"role\": \"assistant\", \"content\": null, \"tool_calls\": [...]}. The reasoning page's Go example appends the whole returned message \"as-is\". The docs do not use \"must\" for this in the pages I read.\n- Reasoning preservation: pass back message.reasoning (string) or message.reasoning_details (array) on the assistant message. reasoning_content is an alias for reasoning. For reasoning_details, \"the entire sequence of consecutive reasoning blocks must match the outputs\" and \"you cannot rearrange or modify\" it. Reasoning types: reasoning.summary, reasoning.encrypted, reasoning.text.\n\n12. Provider preferences (verbatim examples):\n{\"provider\": {\"data_collection\": \"deny\"}}\n{\"provider\": {\"zdr\": true}}\n{\"provider\": {\"require_parameters\": true}}\n{\"provider\": {\"allow_fallbacks\": false}}\n- data_collection: \"allow\" (default) or \"deny\". deny means \"use only providers which do not collect user data\".\n- zdr: boolean. true means \"only ZDR endpoints\". Safety Retention endpoints are also eligible unless your privacy settings or guardrail are set to ZDR only. zdr false or absent has no effect.\n- require_parameters: default false. true excludes providers that do not support every request parameter.\n- allow_fallbacks: default true. false stops fallback to other providers.\n- Other fields exist: order, only, ignore, sort, quantizations, max_price, enforce_distillable_text, and others.\n\n13. Reasoning (reasoning-tokens page):\n{\"reasoning\": {\"effort\": \"high\"}}  or  {\"reasoning\": {\"max_tokens\": 2000}}  or  {\"reasoning\": {\"enabled\": true}}  or  {\"reasoning\": {\"effort\": \"low\", \"exclude\": true}}\n- effort values: \"max\", \"xhigh\", \"high\", \"medium\", \"low\", \"minimal\", \"none\". Top-level reasoning_effort is also accepted.\n- Use one of effort or max_tokens, not both. A request that sets both is rejected.\n- exclude: honored only on Chat Completions; the reasoning still runs and is still billed.\n- Model support: effort is for OpenAI reasoning and Grok models. max_tokens is for Gemini thinking and Anthropic reasoning models. Per-model support is in GET /api/v1/models as reasoning.supported_efforts.\n- Do not send \"none\" on models with reasoning.mandatory true.\n\n14. Usage: the example shows usage.prompt_tokens, completion_tokens, total_tokens. Reasoning tokens: usage.completion_tokens_details.reasoning_tokens (verbatim in the reasoning page). Summary only, not verbatim: prompt_tokens_details.cached_tokens (sibling fields audio_tokens, cache_write_tokens, video_tokens), cost (number or null), cost_details (CostDetails), is_byok, server_tool_use_details. Verify against a live response.\n\n15. Errors:\n- HTTP error body (verbatim example): {\"error\": {\"code\": 400, \"message\": \"Invalid request parameters\"}}. Optional openrouter_metadata (object) and user_id (string) sit beside error. error.code is an integer and error.message a string (summary); metadata is optional.\n- Status codes documented: 400, 401, 402, 403, 404, 408, 413, 422, 429, 500, 502 (\"Provider returned error\"), 503, 524, 529.\n- Mid-generation provider error: finish_reason enum (verbatim) is tool_calls, stop, length, content_filter, error, null. Summary only: a streamed chunk carries a top-level error object with code, message and metadata.error_type (ApiErrorType, e.g. rate_limit_exceeded, provider_unavailable). The non-streaming behavior is not stated.\n- Reasoning exhausting the budget gives finish_reason \"length\" with empty content (verbatim, reasoning page).\n\nNOT SETTLED BY THE PAGES: Gemini generateContent auth header; toolConfig/functionCallingConfig mode values; functionResponse role; generateContent thought-signature rule; free model-check endpoint; thinkingBudget support on Gemini 4; OpenRouter X-Title; in-stream error shape beyond the summary."
}
```

**Tool result:**

```
{"success":true,"message":"Report delivered to your caller."}
```

### Brief from the main session's AI to this helper · 2026-12-17 13:54:14

```
The coordinator sent a message while you were working:
Follow-up: I will use the Gemini Interactions API (POST /v1beta/interactions) for gemini-4-hydrogen, not generateContent. Please re-read the Interactions API pages on aistudio.google.com/docs (interactions overview, function calling REST examples, thinking, thought signatures, structured output, and the API reference for interactions) and answer precisely with exact field names and JSON shapes, saying "not stated" where a page does not settle it:
1. Endpoint URL, auth header (x-goog-api-key?), and any version header.
2. Request body fields: model, input (string vs list; what list items look like: user turns, model steps), system_instruction (shape), tools (shape of a function tool: type/name/description/parameters), tool_choice values, generation_config fields (thinking_level values, max_output_tokens name, temperature support), response format / JSON-schema output field for structured output.
3. Stateless multi-turn: how to send the full history myself (without previous_interaction_id), including the previous model's thought steps (with signature), function_call steps, and my function_result steps. Exact shape of a function_call step (type, id, name, arguments?) and of a function_result step (type, call_id?, name, result?). Must thought steps be resent unchanged?
4. Storage / privacy: is there a "store" field (store: false) so the interaction is not kept on Google's servers? What is the default retention, and does previous_interaction_id require storing? Quote the sentence.
5. Response: status values (completed, requires_action, failed, incomplete, in_progress?), the step types that can appear in "steps" (thought, model_output, function_call, ...), and the usage field names (total_input_tokens, total_output_tokens, total_thought_tokens, total_cached_tokens, total_tool_use_tokens, total_tokens).
6. How a blocked/safety response or an error appears (error body shape, status "failed" with an error field?).
7. Any free endpoint to check that a model exists (GET /v1beta/models/{model}).
Keep it compact, numbered, with short JSON snippets.

Address this before completing your current task.
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/api-reference/interactions-api/create-interaction",
 "prompt": "Verbatim where possible: the endpoint URL and HTTP method; auth header and any required version header (e.g. Api-Revision); the full request body property list with types (model, input, system_instruction, tools, tool_choice, generation_config, response_format or output schema, previous_interaction_id, store, stream, background); the input item shapes (user turns, model steps, function_call, function_result, thought steps) with exact field names; generation_config fields (thinking_level values, max_output_tokens, temperature); the response Interaction object fields (id, status values, steps, usage fields such as total_input_tokens, total_output_tokens, total_thought_tokens, total_cached_tokens, total_tool_use_tokens, total_tokens); and any error response shape. Quote exact names and enum values, and say \"not stated\" where absent."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/api-reference/interactions-api",
 "prompt": "Report exactly: the endpoints listed (method and path), auth header and any version header such as Api-Revision, the step types and content types documented, status values, the store field and its description, and any statement about data retention for stored interactions (quote exact sentences). Say \"not stated\" where absent."
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/docs/function-calling",
 "prompt": "Find the sections on stateless multi-turn function calling with the Interactions API: how to send the full history back, the exact shape of the function_call step (type, id, name, arguments) and of the function_result step (type, call_id, name, result), and whether thought steps must be resent. Quote the exact JSON shapes and sentences. Say \"not stated\" where absent.",
 "offset": 139938
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/docs/structured-output",
 "prompt": "Report exactly: how to request structured JSON output with the Interactions API (the exact field name for the schema or response format, e.g. response_format, output, or generation_config), the JSON shape, and any note on store or stateless use. Quote exact field names. Say \"not stated\" where absent."
}
```

**Tool result:**

````
Fetched https://aistudio.google.com/docs/function-calling from a non-preapproved source (HTTP 200 OK, text/markdown, 160304 characters, shown from character 139938).
<fetched-web-content>
: interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
    }
  }
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"
    "strings"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

type callState struct {
    id        string
    name      string
    arguments *strings.Builder
}

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    weatherTool := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("get_weather"),
        Description: genai.Ptr("Gets the weather for a given location."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "location": map[string]any{
                    "type":        "string",
                    "description": "The city and state",
                },
            },
            "required": []string{"location"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model:  interactions.Model("gemini-4-hydrogen"),
                Input:  interactions.NewInteractionsInput("What is the weather in Paris?"),
                Tools:  []interactions.Tool{weatherTool},
                Stream: genai.Ptr(true),
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }
    defer resp.InteractionSSEStreamEvent.Close()

    currentCalls := make(map[int]*callState)
    var toolCalls []map[string]any

    for resp.InteractionSSEStreamEvent.Next() {
        event := resp.InteractionSSEStreamEvent.Value()
        if stepStart := event.GetDataStepStart(); stepStart != nil {
            if fcStep := stepStart.GetStepFunctionCall(); fcStep != nil {
                idx := stepStart.Index
                builder := &strings.Builder{}
                if len(fcStep.Arguments) > 0 {
                    builder.WriteString(fmt.Sprint(fcStep.Arguments))
                }
                currentCalls[idx] = &callState{
                    id:        fcStep.ID,
                    name:      fcStep.Name,
                    arguments: builder,
                }
            }
        } else if stepDelta := event.GetDataStepDelta(); stepDelta != nil {
            idx := stepDelta.Index
            if argsDelta := stepDelta.GetDeltaArgumentsDelta(); argsDelta != nil {
                if argsDelta.Arguments != nil {
                    if call, ok := currentCalls[idx]; ok {
                        call.arguments.WriteString(*argsDelta.Arguments)
                    }
                }
            } else if textDelta := stepDelta.GetDeltaText(); textDelta != nil {
                fmt.Print(textDelta.GetText())
            }
        } else if completed := event.GetDataInteractionCompleted(); completed != nil {
            for _, call := range currentCalls {
                toolCalls = append(toolCalls, map[string]any{
                    "type":      "function_call",
                    "id":        call.id,
                    "name":      call.name,
                    "arguments": call.arguments.String(),
                })
            }
            fmt.Println("\nFinal tool calls ready to execute:")
            fmt.Println(toolCalls)
        }
    }
}
```

C#

```csharp
using System.Text;
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var weatherTool = Tool.CreateFunction(new Function
{
    Name = "get_weather",
    Description = "Gets the weather for a given location.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["location"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "The city and state",
            },
        },
        ["required"] = new List<string> { "location" },
    },
});

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr("What is the weather in Paris?"),
    Tools = new List<Tool> { weatherTool },
    Stream = true,
});

var currentCalls = new Dictionary<int, (string Id, string Name, StringBuilder Args)>();

if (response.InteractionSSEStreamEvent != null)
{
    await foreach (var sseEvent in response.InteractionSSEStreamEvent)
    {
        if (sseEvent.GetDataStepStart() is { } stepStart
            && stepStart.GetStepFunctionCall() is { } fcStep)
        {
            var argsBuilder = new StringBuilder();
            if (fcStep.Arguments is { Count: > 0 })
            {
                argsBuilder.Append(JsonSerializer.Serialize(fcStep.Arguments));
            }
            currentCalls[stepStart.Index] = (fcStep.Id, fcStep.Name, argsBuilder);
        }
        else if (sseEvent.GetDataStepDelta() is { } stepDelta)
        {
            if (stepDelta.GetDeltaArgumentsDelta() is { Arguments: not null } argsDelta
                && currentCalls.TryGetValue(stepDelta.Index, out var call))
            {
                call.Args.Append(argsDelta.Arguments);
            }
            else if (stepDelta.GetDeltaText() is { } textDelta)
            {
                Console.Write(textDelta.Text);
            }
        }
        else if (sseEvent.GetDataInteractionCompleted() != null)
        {
            var toolCalls = currentCalls.Values.Select(c => new
            {
                type = "function_call",
                id = c.Id,
                name = c.Name,
                arguments = c.Args.Length > 0
                    ? JsonSerializer.Deserialize<Dictionary<string, object>>(c.Args.ToString())
                    : new Dictionary<string, object>(),
            }).ToList();

            Console.WriteLine("\nFinal tool calls ready to execute:");
            Console.WriteLine(JsonSerializer.Serialize(
                toolCalls, new JsonSerializerOptions { WriteIndented = true }));
        }
    }
}
```

### Stream function call arguments (Preview) {#stream-function-call-arguments}

By default, the API buffers function call arguments until the full call completes. On `v1beta` with Gemini 3 and later models, set `stream_function_call_arguments` to `true` inside `generation_config` to receive partial JSON chunks in `arguments_delta` events as the model generates them. This keeps connections active during large tool calls, such as writing files.

Python

```python
import json
from google import genai

client = genai.Client(http_options={"api_version": "v1beta"})

write_file_tool = {
    "type": "function",
    "name": "write_file",
    "description": "Writes text content to a file.",
    "parameters": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "content": {"type": "string"},
        },
        "required": ["path", "content"],
    },
}

stream = client.interactions.create(
    model="gemini-4-hydrogen",
    input="Write a haiku about rain to rain.txt.",
    tools=[write_file_tool],
    generation_config={
        "stream_function_call_arguments": True,
        "tool_choice": "validated",
    },
    stream=True,
)

buffers = {}
for event in stream:
    if event.event_type == "step.start" and event.step.type == "function_call":
        buffers[event.index] = {"name": event.step.name, "arguments": ""}
    elif event.event_type == "step.delta" and event.delta.type == "arguments_delta":
        chunk = event.delta.arguments or ""
        buffers[event.index]["arguments"] += chunk
        print(chunk, end="", flush=True)
    elif event.event_type == "step.stop" and event.index in buffers:
        call = buffers[event.index]
        print(f"\n{call['name']}: {json.loads(call['arguments'])}")
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({ httpOptions: { apiVersion: 'v1beta' } });

const stream = await client.interactions.create({
  model: 'gemini-4-hydrogen',
  input: 'Write a haiku about rain to rain.txt.',
  tools: [
    {
      type: 'function',
      name: 'write_file',
      description: 'Writes text content to a file.',
      parameters: {
        type: 'object',
        properties: {
          path: { type: 'string' },
          content: { type: 'string' },
        },
        required: ['path', 'content'],
      },
    },
  ],
  generation_config: {
    stream_function_call_arguments: true,
    tool_choice: 'validated',
  },
  stream: true,
});

const buffers = {};
for await (const event of stream) {
  if (event.event_type === 'step.start' && event.step.type === 'function_call') {
    buffers[event.index] = { name: event.step.name, arguments: '' };
  } else if (event.event_type === 'step.delta' && event.delta.type === 'arguments_delta') {
    const chunk = event.delta.arguments ?? '';
    buffers[event.index].arguments += chunk;
    process.stdout.write(chunk);
  } else if (event.event_type === 'step.stop' && buffers[event.index]) {
    const call = buffers[event.index];
    console.log(`\n${call.name}:`, JSON.parse(call.arguments));
  }
}
```

C#

```csharp
using System.Text;
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client(httpOptions: new Google.GenAI.Types.HttpOptions { ApiVersion = "v1beta" });

var writeFileTool = Tool.CreateFunction(new Function
{
    Name = "write_file",
    Description = "Writes text content to a file.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["path"] = new Dictionary<string, object> { ["type"] = "string" },
            ["content"] = new Dictionary<string, object> { ["type"] = "string" },
        },
        ["required"] = new List<string> { "path", "content" },
    },
});

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr("Write a haiku about rain to rain.txt."),
    Tools = new List<Tool> { writeFileTool },
    GenerationConfig = new GenerationConfig
    {
        StreamFunctionCallArguments = true,
        ToolChoice = ToolChoice.CreateToolChoiceType(ToolChoiceType.Validated),
    },
    Stream = true,
});

var buffers = new Dictionary<int, (string Name, StringBuilder Arguments)>();

if (response.InteractionSSEStreamEvent != null)
{
    await foreach (var sseEvent in response.InteractionSSEStreamEvent)
    {
        if (sseEvent.GetDataStepStart() is { } stepStart
            && stepStart.GetStepFunctionCall() is { } fcStep)
        {
            buffers[stepStart.Index] = (fcStep.Name, new StringBuilder());
        }
        else if (sseEvent.GetDataStepDelta() is { } stepDelta
            && stepDelta.GetDeltaArgumentsDelta() is { } argsDelta
            && buffers.TryGetValue(stepDelta.Index, out var call))
        {
            var chunk = argsDelta.Arguments ?? "";
            call.Arguments.Append(chunk);
            Console.Write(chunk);
        }
        else if (sseEvent.GetDataStepStop() is { } stepStop
            && buffers.TryGetValue(stepStop.Index, out var finished))
        {
            var parsed = JsonSerializer.Deserialize<JsonElement>(finished.Arguments.ToString());
            Console.WriteLine($"\n{finished.Name}: {parsed}");
        }
    }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions?alt=sse" \
  -H "Content-Type: application/json" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": "Write a haiku about rain to rain.txt.",
    "generation_config": {
      "stream_function_call_arguments": true,
      "tool_choice": "validated"
    },
    "tools": [{
      "type": "function",
      "name": "write_file",
      "description": "Writes text content to a file.",
      "parameters": {
        "type": "object",
        "properties": {
          "path": {"type": "string"},
          "content": {"type": "string"}
        },
        "required": ["path", "content"]
      }
    }],
    "stream": true
  }'
```

Example SSE response for the function call step:

```none
event: step.start
data: {"index":1,"step":{"id":"WjGHtKV3","signature":"...","type":"function_call","name":"write_file","arguments":{}},"event_type":"step.start"}

event: step.delta
data: {"index":1,"delta":{"arguments":"{\"content\":\"Soft rain taps the pane,\\nCool","type":"arguments_delta"},"event_type":"step.delta"}

event: step.delta
data: {"index":1,"delta":{"arguments":" drops wake the quiet earth.\\n","type":"arguments_delta"},"event_type":"step.delta"}

event: step.delta
data: {"index":1,"delta":{"arguments":"\"","type":"arguments_delta"},"event_type":"step.delta"}

event: step.delta
data: {"index":1,"delta":{"arguments":",\"path\":\"rain.txt","type":"arguments_delta"},"event_type":"step.delta"}

event: step.delta
data: {"index":1,"delta":{"arguments":"\"","type":"arguments_delta"},"event_type":"step.delta"}

event: step.delta
data: {"index":1,"delta":{"arguments":"}","type":"arguments_delta"},"event_type":"step.delta"}

event: step.stop
data: {"index":1,"event_type":"step.stop"}
```

Requirements and tradeoffs:

* Pair with `tool_choice: "validated"` when possible. Streaming disables automatic server-side retry for malformed calls, so [validated mode](/docs/function-calling#function_calling_modes) enforces schema adherence while decoding.
* Accumulate `arguments_delta` strings per step `index`, and parse JSON only on `step.stop`.
* The API returns HTTP `400` in any of the following cases:
  *   `stream` is not `true`.
  *   `tool_choice` is `none`.
  *   Any tool is not a client-side `function` (including built-in tools and remote MCP servers).
  *   A function declares `file_reference` parameters.


## Best practices {#best-practices}

* **Function and Parameter Descriptions:** Be clear and specific.
* **Naming:** Use descriptive names without spaces or special characters.
* **Strong Typing:** Use specific types (integer, string, enum).
* **Tool Selection:** Keep active set to 10-20 tools maximum.
* **Prompt Engineering:** Provide context and instructions.
* **Validation:** Validate function calls before executing.
* **Error Handling:** Implement robust error handling.
* **Security:** Use appropriate authentication for external APIs.

## Workarounds for pre-tool text requirements {#workarounds-for-pre-tool-text-requirements}

**Issue:** If your prompt requires the model to output structured text (XML, YAML, JSON, etc.) (e.g., `<UPDATE>...</UPDATE>`) immediately before making a tool call, the tool call may occasionally fail with `Malformed_Function_Call`.

**Solutions:** The following workarounds resolve this issue:

* **PREFERRED:** Instruct the model to put its pre-tool notes inside a dedicated `update()` function call instead of raw text (details below).
* Instruct the model to write notes as Markdown headers (`# UPDATE`, `## PLAN`) instead of structured text.
* Do not require the model to output text before tool calls.

### Preferred workaround: Wrap working notes in a dedicated function call {#preferred-workaround}

Instead of the original instruction:

```html
Before calling a tool, in every response you MUST first output a single `<UPDATE>` part as specified, don't skip this part or any of required sub-tags within `<UPDATE>`.
```

Use this updated instruction:

```html
Before calling any other tool, in every response you MUST first call `update` with all required parameters (previous_step, plan, next_step, external).
```

And update all references to the old `<UPDATE>` XML format in the customer request. Then add the corresponding function declaration for the update function:

```json
{
  "name": "update",
  "description": "Update working notes (previous step analysis, plan, next step, external note).",
  "parameters": {
    "type": "OBJECT",
    "properties": {
      "previous_step": {
        "type": "STRING",
        "description": "Key findings and outcomes since the previous step."
      },
      "plan": {
        "type": "STRING",
        "description": "The current status of the plan."
      },
      "next_step": {
        "type": "STRING",
        "description": "Brief explanation of the immediate next action according to the plan."
      },
      "external": {
        "type": "STRING",
        "description": "A short, plain-language note shown to the User about what you are ABOUT TO DO next."
      }
    },
    "required": [
      "previous_step",
      "plan",
      "next_step",
      "external"
    ]
  }
}
```

Then the model will make two calls in the same step: the `update()` call that replaces the structured XML, and the actual function call it wants to make.

## Notes and limitations {#limitations}

* Only a [subset of the OpenAPI schema](/api-reference/generate-content#Resource:Tool) is supported.
* **Conditional `anyOf` and `oneOf` parameter schemas:** Top-level function
  `parameters` must use `"type": "object"` and cannot be a top-level `anyOf`
  union. When you combine `"type": "object"` and `properties` with a sibling
  `anyOf` or `oneOf`, the API ignores the union branches during generation. To
  enforce conditional object schemas, place a standalone `anyOf` with
  self-contained object branches inside a nested parameter property. You can
  also split mutually exclusive actions into separate functions or validate the
  arguments in your application code. See
  [Combining schemas](/docs/structured-output#combining-schemas) for details.
* For `any` mode, very large or deeply nested schemas may be rejected.
* Supported parameter types in Python are limited.

### Simplifying complex function schemas {#simplifying-complex-schemas}

When you use `any` mode or define complex parameter schemas, the API compiles
your function declarations into a state machine that constrains token
generation. This state machine enforces limits on total states, branching
paths, and nesting depth. If the combined complexity of your tools exceeds
these limits, the API rejects the request with a `400 INVALID_ARGUMENT` error.

To fix schema rejection errors, reduce the structural depth and branching
factor of your declarations. You can simplify complex function schemas in
several ways:

* **Split large tool sets and move rules to descriptions:** Constrained
  decoding evaluates all declared tools together. Limit the number of functions
  in a single request and split monolithic functions into smaller, focused
  tools. Move complex formatting rules into field `description` properties or
  system instructions, which guide the model without expanding the grammar.
* **Flatten nested objects and bound recursion:** Replace deeply nested object
  hierarchies with flatter structures. If you use `$defs` and `$ref` for
  recursive types, make the recursive reference optional or nullable. Avoid
  recursing through required properties or arrays with `minItems` greater than
  zero.
* **Reduce branching from optional fields, enums, and unions:** Optional
  properties, `enum` values, and `anyOf` branches multiply the branching paths
  in the output grammar. Mark properties as `required` where possible and allow
  `null` values when a field can be empty. Trim large `enum` lists and simplify
  `anyOf` unions, or include the constraint in your prompt (for example, with a
  Pydantic schema) as a softer restriction.
* **Shorten property names and drop array bounds:** Property keys consume
  states proportional to their character length. Array bounds such as
  `minItems` and `maxItems` also duplicate the item schema for each counted
  position. Use concise property names, remove unused fields, and either
  include array bounds in your prompt (for example, with a Pydantic schema) as
  a softer restriction or check array lengths in your application code.


</fetched-web-content>
````

**Tool result:**

````
Fetched https://aistudio.google.com/api-reference/interactions-api from a non-preapproved source (HTTP 200 OK, text/markdown, 171070 characters, truncated to the first 39929, then a model-extracted summary of the rest; the final 31141 characters were not read — to read on, call WebFetch again with the same url and offset: 139929).
<fetched-web-content>
> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Gemini Interactions API

> **Note:**
> 
> **Recommended:** The **Interactions API** is the recommended standard API for all new projects and applications using Gemini. It is optimized for agentic workflows, server-side state management, and real-time conversations.

> **Note:**
> 
> You are viewing the beta version of the Interactions API. Endpoints are under `/v1beta/`. The stable [v1 version](/api-reference/interactions-api?api-version=v1) is also available.

The Gemini Interactions API allows developers to build generative AI applications using Gemini models. Gemini is our most capable model, built from the ground up to be multimodal. It can generalize and seamlessly understand, operate across, and combine different types of information including language, images, audio, video, and code. You can use the Gemini API for use cases like reasoning across text and images, content generation, dialogue agents, summarization and classification systems, and more.

## Methods {#methods}

<table>
<thead>
<tr>
<th>

Method

</th>
<th>

HTTP request

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Creating an interaction](/api-reference/interactions-api/create-interaction)

</th>
<th>

`POST` `/v1beta/interactions`

Creates a new interaction.

</th>
</tr>
<tr>
<td>

[Canceling an interaction](/api-reference/interactions-api/cancel-interaction-by-id)

</td>
<td>

`POST` `/v1beta/interactions/{id}/cancel`

Cancels an interaction by id.

</td>
</tr>
<tr>
<td>

[Getting an interaction](/api-reference/interactions-api/get-interaction-by-id)

</td>
<td>

`GET` `/v1beta/interactions/{id}`

Retrieves the full details of a single interaction based on its `Interaction.id`.

</td>
</tr>
<tr>
<td>

[Deleting an interaction](/api-reference/interactions-api/delete-interaction)

</td>
<td>

`DELETE` `/v1beta/interactions/{id}`

Deletes the interaction by id.

</td>
</tr>
</tbody>
</table>

## Resources {#resources}

### Interaction {#Resource:Interaction}

The Interaction resource.

**Properties:**

**id**: required `string`

Output only. A unique identifier for the interaction completion.

**status**: required `string enum`

Output only. The status of the interaction.

Possible values:

- `in_progress`: The interaction is in progress.
- `requires_action`: The interaction requires action/input from the user.
- `completed`: The interaction is completed.
- `failed`: The interaction failed.
- `cancelled`: The interaction was cancelled.
- `incomplete`: The interaction is completed, but contains incomplete results (e.g. hitting max_tokens).
- `requires_continuation`: The interaction requires at least one more request for it to be completed. The next request should set the continuation_token to the one returned by this request.

**created**: required `string`

Output only. The time at which the response was created in ISO 8601 format (YYYY-MM-DDThh:mm:ssZ).

**updated**: required `string`

Output only. The time at which the response was last updated in ISO 8601 format (YYYY-MM-DDThh:mm:ssZ).

**steps**: required [`Step`](/api-reference/interactions-api#Resource:Step) `array`

Output only. The steps that make up the interaction, when included in the response.

**model**: `ModelOption`

The name of the `Model` used for generating the interaction.

Possible values:

- `gemma-4-26b-a4b-it`: Gemma 4 26B A4B IT
- `gemma-4-31b-it`: Gemma 4 31B IT
- `gemini-flash-latest`: Latest release of Gemini Flash
- `gemini-flash-lite-latest`: Latest release of Gemini Flash-Lite
- `gemini-pro-latest`: Latest release of Gemini Pro
- `gemini-2.5-flash`: Our first hybrid reasoning model which supports a 1M token context window and has thinking budgets.
- `gemini-2.5-pro`: Our state-of-the-art multipurpose model, which excels at coding and complex reasoning tasks.
- `gemini-2.5-flash-lite`: Our smallest and most cost effective model, built for at scale usage.
- `gemini-3.5-flash-lite`: Gemini 3.5 Flash-Lite - Our fastest, most cost-effective 3.5 model for high-throughput execution.
- `gemini-2.5-flash-image`: Our native image generation model, optimized for speed, flexibility, and contextual understanding. Text input and output is priced the same as 2.5 Flash.
- `gemini-3-flash-preview`: Our most intelligent model built for speed, combining frontier intelligence with superior search and grounding.
- `gemini-3.1-pro-preview`: Our latest SOTA reasoning model with unprecedented depth and nuance, and powerful multimodal understanding and coding capabilities.
- `gemini-3.1-pro-preview-customtools`: Gemini 3.1 Pro Preview optimized for custom tool usage
- `gemini-3.1-flash-lite`: Our most cost-efficient model, optimized for high-volume agentic tasks, translation, and simple data processing.
- `gemini-3.1-flash-lite-image`: Gemini 3.1 Flash Lite Image.
- `gemini-3-pro-image`: Gemini 3 Pro Image
- `nano-banana-pro-preview`: Gemini 3 Pro Image Preview
- `gemini-3.1-flash-image`: Gemini 3.1 Flash Image.
- `gemini-nano-banana-2.1`: Gemini Nano Banana 2.1.
- `gemini-nano-banana-3`: Gemini Nano Banana 3.
- `gemini-3.1-flash-tts-preview`: Gemini 3.1 Flash TTS: Powerful, low-latency speech generation. Enjoy natural outputs, steerable prompts, and new expressive audio tags for precise narration control.
- `gemini-3.5-flash`: Gemini 3.5 Flash - Our earlier Flash model, built for speed and foundational performance across routine, high-throughput workloads.
- `gemini-3.6-flash`: Gemini 3.6 Flash - Our previous generation Flash model, balancing speed and multimodal capabilities across general agentic and everyday tasks.
- `gemini-3.7-flash`: Gemini 3.7 Flash - Our high-speed, efficient Flash model built for everyday coding, agentic tool use, and reliable multi-step execution.
- `gemini-3.8-flash`: Gemini 3.8 Flash - Our most intelligent Flash model, engineered for long-horizon software engineering, autonomous agents, and complex enterprise workflows.
- `gemini-4-argon`: Gemini 4 Argon - Our new frontier model, built to solve the hardest problems with depth and precision across real-world software engineering and knowledge work.
- `gemini-4-carbon`: Gemini 4 Carbon - Our most capable reasoning model, built for sustained agentic coding, multimodal knowledge work, scientific discovery, and cybersecurity defense.
- `gemini-4-hydrogen`: Gemini 4 Hydrogen - A model with frontier-level intelligence, built for fast, dependable execution across coding, agentic workflows, and multimodal knowledge work.
- `gemini-4-neon`: Gemini 4 Neon - Frontier-level intelligence with fast end-to-end task completion across complex software engineering, analytical, and science workflows.
- `gemini-3.8-flash-tts`: Gemini 3.8 Flash TTS - Flagship TTS model for Voice Design and dual-speaker screenplay control. Prompt custom vocal personas, direct line-by-line delivery, and add vocal bursts.
- `gemini-3.8-flash-lite-tts`: Gemini 3.8 Flash Lite TTS - High-speed and cost-efficient, ideal for rapid dubbing, media localization, and high-throughput voice agents. Direct replacement for gemini-3.1-flash-tts-preview.
- `gemini-3.5-transcribe`: Gemini 3.5 Transcribe - Low-latency speech-to-text model with utterance-based language detection, speaker diarization, word-level timestamps, and custom vocabulary biasing.
- `gemini-transcribe-1`: Gemini Transcribe 1 - Speech-to-text model for pre-recorded audio up to 8 hours with word-level timestamps, 8-speaker diarization, 1,000-term custom vocabulary, and Smart transcription.
- `lyria-3-clip-preview`: Our low-latency, music generation model optimized for high-fidelity audio clips and precise rhythmic control.
- `lyria-3-pro-preview`: Our advanced, full-song generative model with deep compositional understanding, optimized for precise structural control and complex transitions across diverse musical styles.
- `gemini-robotics-er-1.6-preview`: Gemini Robotics-ER 1.6 Preview
- `gemini-robotics-er-2-preview`: Gemini Robotics Embodied Reasoning 2 Preview
- `lyria-3.5`: Our previous-generation music generation model, optimized for full-length songs with complex structural coherence.
- `lyria-4`: Our next-generation music generation model for full-length songs with instrumental audio references and multi-turn editing.
- `gemini-omni-1.2-flash`: Gemini Omni 1.2 Flash - Our latest multimodal model for fast, conversational video generation, editing, and cinematic control.
- `gemini-omni-1.1-flash`: Our high-performance multimodal model designed for fast, conversational video generation, editing, and cinematic control.
- `gemini-omni-flash-preview`: Preview release of our multimodal model for conversational video generation, editing, and cinematic control.

**generation_config**: `GenerationConfig`

Input only. Configuration parameters for the model interaction.

**seed**: `integer`

Seed used in decoding for reproducibility.

**stop_sequences**: `string array`

A list of character sequences that will stop output interaction.

**tool_choice**: [`ToolChoiceConfig`](/api-reference/interactions-api#Resource:ToolChoiceConfig) or `string enum`

The tool choice configuration.

**Possible Types:** {.api-ref-label}

**[ToolChoiceConfig](/api-reference/interactions-api#Resource:ToolChoiceConfig)**

The tool choice configuration containing allowed tools.

**allowed_tools**: `AllowedTools`

The allowed tools.

**mode**: `string enum`

The mode of the tool choice.

Possible values:

- `auto`: Auto tool choice.
- `any`: Any tool choice.
- `none`: No tool choice.
- `validated`: Validated tool choice.

**tools**: `string array`

The names of the allowed tools.

**string enum**

Possible values:

- `auto`: Auto tool choice.
- `any`: Any tool choice.
- `none`: No tool choice.
- `validated`: Validated tool choice.

**stream_function_call_arguments**: `boolean`

When true, the arguments of a single function call stream out in multiple `arguments_delta` pieces. Independent of the tool choice mode.

**thinking_level**: `ThinkingLevel`

The level of thought tokens that the model should generate.

Possible values:

- `minimal`: Little to no thinking.
- `low`: Low thinking level.
- `medium`: Medium thinking level.
- `high`: High thinking level.
- `xhigh`: Extra high thinking level, above `high`.

**thinking_summaries**: `ThinkingSummaries`

Whether to include thought summaries in the response.

Possible values:

- `auto`: Auto thinking summaries.
- `none`: No thinking summaries.

**max_output_tokens**: `integer`

The maximum number of tokens to include in the response.

**video_config**: `VideoConfig`

Configuration for video generation.

**task**: `string enum`

Optional task mode for video generation. If not specified, the model automatically determines the appropriate mode based on the provided text prompt and input media.

Possible values:

- `text_to_video`: Generates video solely from a text prompt.
- `image_to_video`: Generates video from one or two source images. The first image defines the starting frame, and the optional second image defines the ending frame.
- `reference_to_video`: Generates video using reference media (such as images, audio, or video).
- `edit`: Modifies an existing input video.
- `extend`: Extends an existing input video.

**transcription_config**: `TranscriptionConfig`

Optional. Configuration for speech recognition (transcription). If present, ASR is enabled.

**language_codes**: `string array`

Optional. BCP-47 language codes providing hints about the languages present in the audio. If omitted or empty, defaults to automatic language detection.

**custom_vocabulary**: `string array`

Optional. A list of custom vocabulary phrases to bias the speech recognition model toward recognizing specific terms.

**mode**: `TranscriptionMode` or `string enum`

Discriminated transcription mode options or enum.

**Possible Types:** {.api-ref-label}

**SmartTranscriptionMode**

Configuration for smart transcription mode.

**type**: required `object`

Value: `smart`

**source_text**: `string`

The source text to be edited or rewritten via voice instructions. When provided, the model performs voice-driven editing and outputs the finalized replacement text.

**VerbatimTranscriptionMode**

Configuration for verbatim transcription mode.

**type**: required `object`

Value: `verbatim`

**timestamp_granularities**: `string array`

Optional. The granularity of timestamps to include in the transcription output. Supported values: "word". If empty, no timestamps are generated.

**diarization_mode**: `string`

Optional. Configures speaker diarization. Supported values: "speaker".

**string enum**

Possible values:

- `verbatim`: Verbatim transcription mode.
- `smart`: Smart transcription mode.

**structured_speech_config**: `SpeakerConfig` or `SpeechConfig array`

Speech and multi-speaker configuration.

**Possible Types:** {.api-ref-label}

**SpeakerConfig**

Configuration for multi-speaker and speech generation.

**speakers**: `SpeechConfig array`

Individual speaker configurations.

**voice**: `string`

The voice of the speaker.

**language**: `string`

The language of the speech.

**speaker**: `string`

The speaker's name, it should match the speaker name given in the prompt.

**text_normalization**: `string enum`

Controls text normalization before speech synthesis.

Possible values:

- `auto`: Automatically determines whether to apply text normalization based on the model and speech mode.
- `enabled`: Enables text normalization for numbers, currencies, dates, and units.
- `disabled`: Disables text normalization for pre-normalized or phonetic inputs.

**SpeechConfig array**

The configuration for speech interaction.

**voice**: `string`

The voice of the speaker.

**language**: `string`

The language of the speech.

**speaker**: `string`

The speaker's name, it should match the speaker name given in the prompt.

**cache_control**: `RequestCacheControl` or `string enum`

Input only. Request-level prefix caching controls for this turn. When omitted, the project or platform default applies. Not stored or inherited across `previous_interaction_id` turns.

**Possible Types:** {.api-ref-label}

**RequestCacheControl**

Request-level prefix caching controls.

**mode**: required `string enum`

Request-level prefix caching mode. Omitting `cache_control` applies the project or platform default.

Possible values:

- `off`: Disables all cache writes for this turn while still allowing cached-read lookups.

**string enum**

Possible values:

- `off`: Disables all cache writes for this turn while still allowing cached-read lookups.

**system_instruction**: `string`

System instruction for the interaction.

**tools**: [`Tool`](/api-reference/interactions-api#Resource:Tool) `array`

A list of tool declarations the model may call during interaction.

**input**: [`Content`](/api-reference/interactions-api#Resource:Content) or [`Content`](/api-reference/interactions-api#Resource:Content) `array` or [`Step`](/api-reference/interactions-api#Resource:Step) `array` or `string`

The input for the interaction.

**usage**: `Usage`

Output only. Statistics on the interaction request's token usage.

**total_input_tokens**: `integer`

Number of tokens in the prompt (context).

**initial_input_tokens**: `integer`

Number of input tokens used in the first turn of this interaction.

**input_tokens_by_modality**: `ModalityTokens array`

A breakdown of input token usage by modality.

**modality**: `ResponseModality`

The modality associated with the token count.

Possible values:

- `text`: Indicates the model should return text.
- `image`: Indicates the model should return images.
- `audio`: Indicates the model should return audio.
- `video`: Indicates the model should return video.
- `document`: Indicates the model should return documents.

**tokens**: `integer`

Number of tokens for the modality.

**total_cached_tokens**: `integer`

Number of tokens in the cached part of the prompt (the cached content).

**cached_tokens_by_modality**: `ModalityTokens array`

A breakdown of cached token usage by modality.

**modality**: `ResponseModality`

The modality associated with the token count.

Possible values:

- `text`: Indicates the model should return text.
- `image`: Indicates the model should return images.
- `audio`: Indicates the model should return audio.
- `video`: Indicates the model should return video.
- `document`: Indicates the model should return documents.

**tokens**: `integer`

Number of tokens for the modality.

**total_output_tokens**: `integer`

Total number of tokens across all the generated responses.

**output_tokens_by_modality**: `ModalityTokens array`

A breakdown of output token usage by modality.

**modality**: `ResponseModality`

The modality associated with the token count.

Possible values:

- `text`: Indicates the model should return text.
- `image`: Indicates the model should return images.
- `audio`: Indicates the model should return audio.
- `video`: Indicates the model should return video.
- `document`: Indicates the model should return documents.

**tokens**: `integer`

Number of tokens for the modality.

**total_tool_use_tokens**: `integer`

Number of tokens present in tool-use prompt(s).

**tool_use_tokens_by_modality**: `ModalityTokens array`

A breakdown of tool-use token usage by modality.

**modality**: `ResponseModality`

The modality associated with the token count.

Possible values:

- `text`: Indicates the model should return text.
- `image`: Indicates the model should return images.
- `audio`: Indicates the model should return audio.
- `video`: Indicates the model should return video.
- `document`: Indicates the model should return documents.

**tokens**: `integer`

Number of tokens for the modality.

**total_thought_tokens**: `integer`

Number of tokens of thoughts for thinking models.

**total_tokens**: `integer`

Total token count for the interaction request (prompt + responses + other internal tokens).

**grounding_tool_count**: `GroundingToolCount array`

Grounding tool count.

**type**: `string enum`

The grounding tool type associated with the count.

Possible values:

- `google_search`: Grounding with Google Web Search and Image Search, & Web Grounding for Enterprise.
- `google_maps`: Grounding with Google Maps.

**count**: `integer`

The number of grounding tool counts.

**response_format**: [`ResponseFormat`](/api-reference/interactions-api#Resource:ResponseFormat) or [`ResponseFormat`](/api-reference/interactions-api#Resource:ResponseFormat) `array`

Enforces that the generated response is a JSON object that complies with the JSON schema specified in this field.

**Possible Types:** {.api-ref-label}

**[ResponseFormat](/api-reference/interactions-api#Resource:ResponseFormat)**

**[ResponseFormat](/api-reference/interactions-api#Resource:ResponseFormat) array**

A list where each item is one of: `AudioResponseFormat`, `ImageResponseFormat`, `TextResponseFormat`, `VideoResponseFormat`.

**previous_interaction_id**: `string`

The ID of the previous interaction, if any.

**environment**: [`EnvironmentConfig`](/api-reference/interactions-api#Resource:EnvironmentConfig) or `string`

The environment configuration for the interaction. Can be an object specifying remote environment sources or a string referencing an existing environment ID.

**Possible Types:** {.api-ref-label}

**[EnvironmentConfig](/api-reference/interactions-api#Resource:EnvironmentConfig)**

Configuration for a custom environment.

**type**: required `object`

Value: `remote`

**sources**: `Source array`

**type**: `string enum`

Possible values:

- `gcs`: A Cloud Storage bucket.
- `inline`: Inline content.
- `repository`: A generic repository. The protocol prefix in the source URL identifies the provider (e.g., github://, gcs://).

**source**: `string`

The source of the environment. For Cloud Storage, this is the Cloud Storage path. For GitHub, this is the GitHub path.

**target**: `string`

Where the source should appear in the environment.

**content**: `string`

The inline content if `type` is `INLINE`.

**encoding**: `string`

Optional encoding for inline content (e.g. `base64`).

**network**: [`EnvironmentNetworkEgressAllowlist`](/api-reference/interactions-api#Resource:EnvironmentNetworkEgressAllowlist) or `string enum`

Network configuration for the environment.

**Possible Types:** {.api-ref-label}

**[EnvironmentNetworkEgressAllowlist](/api-reference/interactions-api#Resource:EnvironmentNetworkEgressAllowlist)**

Network egress configuration for the environment.

**allowlist**: `EgressRule array` or `string enum`

List of allowed domains and their configurations. Set to `"disabled"` to block all network egress.

**Possible Types:** {.api-ref-label}

**EgressRule array**

A single domain allowlist rule with optional header injection.

**domain**: required `string`

Domain to allow outbound requests to. Supports wildcards (e.g. '*.googleapis.com'). Use '*' to allow all domains.

**transform**: `object`

Headers to inject into requests matching this rule. Key: header name (e.g., "Authorization"). Value: header value (e.g., "Bearer your-token").

**credential**: `string`

Optional. Reference to a server-managed Credential resource by ID.

**string enum**

Possible values:

- `disabled`: All network egress is blocked.

**string enum**

Possible values:

- `disabled`: All network egress is blocked.

**environment_id**: `string`

Optional. The environment ID for the interaction. If specified, the request will update the existing environment instead of creating a new one; creation-only fields (`env` and `sources`) cannot be updated when resuming an existing environment.

**env**: `object` or `string`

Environment variables to set in the sandbox environment.

**Possible Types:** {.api-ref-label}

**string**

A direct string value.

**mode**: `string enum`

The compute lifecycle mode for this environment.

Possible values:

- `on_demand`: The compute lifecycle mode for this environment.
- `self_hosted`: The compute lifecycle mode for this environment.

**custom_config**: `object`

Optional. Arbitrary customer-defined JSON configuration passed through to the self-hosted environment poller. Only supported when `mode` is `SELF_HOSTED`.

**string**

A direct string value.

**environment_id**: `string`

Output only. The environment ID for the interaction. Only populated if environment config is set in the request.

**service_tier**: `ServiceTier`

The service tier for the interaction.

Possible values:

- `flex`: Flex service tier.
- `standard`: Standard service tier.
- `priority`: Priority service tier.

**webhook_config**: `WebhookConfig`

Optional. Webhook configuration for receiving notifications when the interaction completes.

**uris**: `string array`

Optional. If set, these webhook URIs will be used for webhook events instead of the registered webhooks.

**user_metadata**: `object`

Optional. The user metadata that will be returned on each event emission to the webhooks.

**safety_settings**: `SafetySetting array`

Safety settings for the interaction.

**type**: required `HarmCategory`

The type of harm category to be blocked.

Possible values:

- `hate_speech`: Content that promotes violence or incites hatred against individuals or groups based on certain attributes.
- `dangerous_content`: Content that promotes, facilitates, or enables dangerous activities.
- `harassment`: Abusive, threatening, or content intended to bully, torment, or ridicule.
- `sexually_explicit`: Content that contains sexually explicit material.
- `jailbreak`: Prompts designed to bypass safety filters.

**threshold**: required `string enum`

The threshold for blocking content. If the harm probability exceeds this threshold, the content will be blocked.

Possible values:

- `block_low_and_above`: Block content with a low harm probability or higher.
- `block_medium_and_above`: Block content with a medium harm probability or higher.
- `block_only_high`: Block content with a high harm probability.
- `off`: Turn off the safety filter entirely.

**method**: `string enum`

Optional. The method for blocking content. If not specified, the default behavior is to use the probability score.

Possible values:

- `severity`: The harm block method uses both probability and severity scores.
- `probability`: The harm block method uses the probability score.

**labels**: `object`

The labels with user-defined metadata for the request. Label keys and values can be no longer than 63 characters (Unicode codepoints) and can only contain lowercase letters, numeric characters, underscores, and dashes. International characters are allowed. Label values are optional. Label keys must start with a letter.

**errors**: `Error array`

Output only. Diagnostic faults / platform errors recorded on the interaction.

**code**: `string`

A URI that identifies the error type.

**message**: `string`

A human-readable error message.

**continuation_token**: `string`

Opaque token to resume a long decode. Output: set when status is REQUIRES_CONTINUATION and decoding can be resumed. Input: pass the latest token back unchanged when creating the next interaction to continue decoding.

**stream**: `boolean`

Input only. Whether the interaction will be streamed.

**store**: `boolean`

Input only. Whether to store the response and request for later retrieval.

**background**: `boolean`

Input only. Whether to run the model interaction in the background.

**agent**: `AgentOption`

The name of the `Agent` used for generating the interaction.

Possible values:

- `deep-research-preview-04-2026`: Gemini Deep Research Agent
- `deep-research-max-preview-04-2026`: Gemini Deep Research Max Agent
- `antigravity-preview-05-2026`: Use the Antigravity managed agent to perform multi-step tasks that require reasoning, file operations, and tool use.
- `antigravity-preview-09-2026`: Use the Antigravity managed agent to perform multi-step tasks that require reasoning, file operations, and tool use.

**agent_config**: `AntigravityAgentConfig` or `DeepResearchAgentConfig` or `DynamicAgentConfig`

Configuration parameters for the agent interaction.

**Possible Types:** {.api-ref-label}

**AntigravityAgentConfig**

Configuration for the Antigravity agent runtime. Provides server-side control over the agent's execution environment and tool configuration.

**type**: required `object`

Value: `antigravity`

**model**: `string`

The model to use for agent reasoning.

**max_total_tokens**: `string`

Max total tokens for the agent run.

**DeepResearchAgentConfig**

Configuration for the Deep Research agent.

**type**: required `object`

Value: `deep-research`

**thinking_summaries**: `ThinkingSummaries`

Whether to include thought summaries in the response.

Possible values:

- `auto`: Auto thinking summaries.
- `none`: No thinking summaries.

**visualization**: `string enum`

Whether to include visualizations in the response.

Possible values:

- `off`: Do not include visualizations.
- `auto`: Automatically include visualizations.

**collaborative_planning**: `boolean`

Enables human-in-the-loop planning for the Deep Research agent. If set to true, the Deep Research agent will provide a research plan in its response. The agent will then proceed only if the user confirms the plan in the next turn.

**DynamicAgentConfig**

Configuration for dynamic agents.

**type**: required `object`

Value: `dynamic`

**max_total_tokens**: `string`

Max total tokens for the agent run.

**Example**

```json
{
  "created": "2025-12-04T15:01:45Z",
  "id": "v1_ChdXS0l4YWZXTk9xbk0xZThQczhEcmlROBIXV0tJeGFmV05PcW5NMWU4UHM4RHJpUTg",
  "model": "gemini-4-hydrogen",
  "object": "interaction",
  "status": "completed",
  "steps": [
    {
      "type": "model_output",
      "content": [
        {
          "type": "text",
          "text": "Hello! I'm doing well, functioning as expected. Thank you for asking! How are you doing today?"
        }
      ]
    }
  ],
  "updated": "2025-12-04T15:01:45Z",
  "usage": {
    "input_tokens_by_modality": [
      {
        "modality": "text",
        "tokens": 7
      }
    ],
    "total_cached_tokens": 0,
    "total_input_tokens": 7,
    "total_output_tokens": 23,
    "total_thought_tokens": 49,
    "total_tokens": 79,
    "total_tool_use_tokens": 0
  }
}
```

## Data Models {#data-models}

### Content {#Resource:Content}

The content of the response.

**Polymorphic Types:**

**[AudioContent](/api-reference/interactions-api#Resource:AudioContent)**

An audio content block.

**type**: required `object`

Value: `audio`

**data**: `string`

The audio content.

**uri**: `string`

The URI of the audio.

**channels**: `integer`

The number of audio channels.

**sample_rate**: `integer`

The sample rate of the audio.

**processing**: `AudioMediaProcessing` or `string enum`

How the model processes this audio for understanding.

**Possible Types:** {.api-ref-label}

**AudioMediaProcessing**

**type**: required `object`

Value: `static`

**start_offset**: `string`

Optional. Segment start time, relative to the start of the audio stream. Specified as a decimal number of seconds followed by an 's' suffix, e.g., "10.5s". Must be non-negative.

**end_offset**: `string`

Optional. Segment end time, relative to the start of the audio stream. Specified as a decimal number of seconds followed by an 's' suffix, e.g., "30s". Must be positive and greater than `start_offset` if `start_offset` is set.

**string enum**

Possible values:

- `static`: All audio placed in context.

**mime_type**: `string enum`

The mime type of the audio.

Possible values:

- `audio/wav`: WAV audio format
- `audio/mp3`: MP3 audio format
- `audio/aiff`: AIFF audio format
- `audio/aac`: AAC audio format
- `audio/ogg`: OGG audio format
- `audio/flac`: FLAC audio format
- `audio/mpeg`: MPEG audio format
- `audio/m4a`: M4A audio format
- `audio/l16`: L16 audio format
- `audio/opus`: OPUS audio format
- `audio/alaw`: ALAW audio format
- `audio/mulaw`: MULAW audio format
- `audio/webm`: WEBM audio format

**Example**

**Audio**

```json
{
  "type": "audio",
  "data": "BASE64_ENCODED_AUDIO",
  "mime_type": "audio/wav"
}
```

**[DocumentContent](/api-reference/interactions-api#Resource:DocumentContent)**

A document content block.

**type**: required `object`

Value: `document`

**data**: `string`

The document content.

**uri**: `string`

The URI of the document.

**resolution**: `MediaResolution`

The resolution of the media. Applicable when PAGE_IMAGE is selected in content_layers.

Possible values:

- `low`: Low resolution.
- `medium`: Medium resolution.
- `high`: High resolution.
- `ultra_high`: Ultra high resolution.

**processing**: `DocumentMediaProcessing` or `string enum`

How the model processes this document for understanding.

**Possible Types:** {.api-ref-label}

**DocumentMediaProcessing**

**type**: required `object`

Value: `static`

**page_options**: `PageProcessingOptions`

Options for paginated documents. Only valid for paginated document MIME types (e.g. PDF, Office documents, and presentations).

**start_page**: `integer`

Optional. 1-indexed start page, inclusive.

**end_page**: `integer`

Optional. 1-indexed end page, inclusive. Must be >= `start_page` if `start_page` is set.

**content_layers**: `string enum array`

Optional. Content layers to extract from a paginated document.

Possible values:

- `page_image`: A rendered image of the page.
- `page_text`: The text of the page.

**spreadsheet_options**: `SpreadsheetProcessingOptions`

Options for spreadsheets. Only valid for spreadsheet MIME types (.xlsx, .xls, .ods).

**visible_cells**: `string`

Optional. The range of cells to extract, in A1 notation (e.g. "A1:D10"). If not set, the full occupied area of the sheet is used.

**sheet_index**: `integer`

Optional. The 1-indexed index of the sheet to extract, in workbook order. If not set, all sheets are extracted.

**content_layers**: `string enum array`

Optional. Content layers to extract from a spreadsheet.

Possible values:

- `visual`: A rendered image of the sheet.
- `data`: Cell values, merges, and formats.
- `formulas`: Formula expressions and their computed results.

**string enum**

Possible values:

- `static`: All extracted pages placed in context.

**mime_type**: `string enum`

The mime type of the document.

Possible values:

- `application/pdf`: PDF document format
- `text/csv`: CSV document format
- `application/vnd.openxmlformats-officedocument.presentationml.presentation`: PPTX presentation format
- `application/vnd.ms-powerpoint`: PPT presentation format
- `application/vnd.oasis.opendocument.presentation`: ODP presentation format
- `application/vnd.openxmlformats-officedocument.wordprocessingml.document`: DOCX document format
- `application/msword`: DOC document format
- `application/vnd.openxmlformats-officedocument.wordprocessingml.template`: DOTX document template format
- `application/vnd.oasis.opendocument.text`: ODT document format
- `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`: XLSX spreadsheet format
- `application/vnd.ms-excel`: XLS spreadsheet format
- `application/vnd.oasis.opendocument.spreadsheet`: ODS spreadsheet format

**Example**

**Document**

```json
{
  "type": "document",
  "data": "BASE64_ENCODED_DOCUMENT",
  "mime_type": "application/pdf"
}
```

**[ImageContent](/api-reference/interactions-api#Resource:ImageContent)**

An image content block.

**type**: required `object`

Value: `image`

**data**: `string`

The image content.

**uri**: `string`

The URI of the image.

**resolution**: `MediaResolution`

The resolution of the media.

Possible values:

- `low`: Low resolution.
- `medium`: Medium resolution.
- `high`: High resolution.
- `ultra_high`: Ultra high resolution.

**annotations**: `ImageAnnotation array`

Metadata and annotations for this image.

**Possible Types:** {.api-ref-label}

**ImageMetadata**

Metadata describing how the model uses an input image.

**type**: required `object`

Value: `image_metadata`

**reference_type**: `string enum`

How the model uses this image.

Possible values:

- `base_image`: The image to edit; the mask is applied to it. At most one per turn. If no image is marked, the model selects the image to edit.
- `mask`: A mask over the base image. White pixels mark the area to edit. Exactly one per masked edit; must match the base image's size.

**ImageUrlCitation**

A URL citation annotation.

**type**: required `object`

Value: `url_citation`

**url**: `string`

The URL.

**title**: `string`

The title of the URL.

**image_url**: `string`

The URL of the image from the source used for grounding.

**mime_type**: `string enum`

The mime type of the image.

Possible values:

- `image/png`: PNG image format
- `image/jpeg`: JPEG image format
- `image/webp`: WebP image format
- `image/heic`: HEIC image format
- `image/heif`: HEIF image format
- `image/gif`: GIF image format
- `image/bmp`: BMP image format
- `image/tiff`: TIFF image format

**Example**

**Image**

```json
{
  "type": "image",
  "data": "BASE64_ENCODED_IMAGE",
  "mime_type": "image/png"
}
```

**[TextContent](/api-reference/interactions-api#Resource:TextContent)**

A text content block.

**text**: required `string`

The text content.

**type**: required `object`

Value: `text`

**annotations**: `Annotation array`

Citation information for model-generated content.

**Possible Types:** {.api-ref-label}

**FileCitation**

A file citation annotation.

**type**: required `object`

Value: `file_citation`

**document_uri**: `string`

The URI of the file.

**file_name**: `string`

The name of the file.

**source**: `string`

Source attributed for a portion of the text.

**custom_metadata**: `object`

User provided metadata about the retrieved context.

**page_number**: `integer`

Page number of the cited document, if applicable.

**media_id**: `string`

Media ID in-case of image citations, if applicable.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**PlaceCitation**

A place citation annotation.

**type**: required `object`

Value: `place_citation`

**place_id**: `string`

The ID of the place, in `places/{place_id}` format.

**name**: `string`

Title of the place.

**url**: `string`

URI reference of the place.

**review_snippets**: `ReviewSnippet array`

Snippets of reviews that are used to generate answers about the features of a given place in Google Maps.

**title**: `string`

Title of the review.

**url**: `string`

A link that corresponds to the user review on Google Maps.

**review_id**: `string`

The ID of the review snippet.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**SpeechAnnotation**

Speech annotation for text content.

**type**: required `object`

Value: `speech_metadata`

**speaker**: `string`

The speaker to associate with this turn.

**style**: `string`

Style instruction for the speech synthesis.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**UrlCitation**

A URL citation annotation.

**type**: required `object`

Value: `url_citation`

**url**: `string`

The URL.

**title**: `string`

The title of the URL.

**image_url**: `string`

The URL of the image from the source used for grounding.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**WordInfo**

Word-level ASR annotation for transcription output. Carries the word text, optional timing, and optional speaker attribution.

**type**: required `object`

Value: `word_info`

**text**: `string`

The transcribed word.

**start_offset**: `string`

Start offset in time of the word relative to the start of the audio. Present when timestamp_granularities contains "word".

**end_offset**: `string`

End offset in time of the word relative to the start of the audio. Present when timestamp_granularities contains "word".

**speaker**: `string`

Optional. Speaker label for this word (e.g. "spk_1", "spk_2"). Present when diarization_mode is set in TranscriptionConfig.

**language_code**: `string`

Optional. Represents the [IETF BCP-47](https://en.wikipedia.org/wiki/IETF_language_tag) language code of the detected language for this word or segment (e.g. "en", "es"). Populated automatically in `verbatim` transcription mode.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**Example**

**Text**

```json
{
  "type": "text",
  "text": "Hello, how are you?"
}
```

**[VideoContent](/api-reference/interactions-api#Resource:VideoContent)**

A video content block.

**type**: required `object`

Value: `video`

**data**: `string`

The video content.

**uri**: `string`

The URI of the video.

**resolution**: `MediaResolution`

The resolution of the media.

Possible values:

- `low`: Low resolution.
- `medium`: Medium resolution.
- `high`: High resolution.
- `ultra_high`: Ultra high resolution.

**processing**: `MediaProcessing` or `string enum`

How

[The verbatim page text stops here, 39929 of 171070 characters in; re-fetching this URL at the same offset returns the same split. What follows is a model-extracted summary, for your request, of the remaining 131141 characters (its final 31141 characters were not read at all).]
**Endpoints:** Only one is visible: `POST https://generativelanguage.googleapis.com/v1beta/interactions`. The content is truncated, so others may exist.

**Auth header:** `x-goog-api-key: $GEMINI_API_KEY`. The examples also send `Content-Type: application/json`.

**Version header (e.g., Api-Revision):** Not stated. The only version appears in the URL path (`v1beta`).

**Step types documented:**
- CodeExecutionCallStep
- CodeExecutionResultStep
- FileSearchCallStep
- FileSearchResultStep
- FunctionCallStep
- FunctionResultStep
- GoogleMapsCallStep
- GoogleMapsResultStep
- GoogleSearchCallStep
- GoogleSearchResultStep
- McpServerToolCallStep
- McpServerToolResultStep
- ModelOutputStep (the section is cut off)

**Content types documented:** The visible text names AudioContent, DocumentContent, Function, ImageContent, TextContent, and VideoContent as result item types. ModelOutputStep references a `Content` array, but its details are cut off.

**Status values:**
- in_progress
- requires_action
- completed
- failed
- cancelled
- incomplete
- requires_continuation (listed only under InteractionStatusUpdate)

**Store field and description:** Not stated.

**Data retention statement for stored interactions:** Not stated.
</fetched-web-content>
````

**Tool result:**

````
Fetched https://aistudio.google.com/docs/structured-output from a non-preapproved source (HTTP 200 OK, text/markdown, 69419 characters, truncated to the first 39937, then a model-extracted summary of the rest).
<fetched-web-content>
> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Structured outputs

You can configure Gemini models to generate responses that adhere to a provided
JSON Schema. This ensures predictable, type-safe results and simplifies
extracting structured data from unstructured text.

Using structured outputs is ideal for:

* **Data extraction:** Pull specific information like names and dates from text.
* **Structured classification:** Classify text into predefined categories.
* **Agentic workflows:** Generate structured inputs for tools or APIs.

In addition to supporting JSON Schema in the REST API, the Google GenAI SDKs
allow defining schemas using
[Pydantic](https://docs.pydantic.dev/latest/) (Python) and
[Zod](https://zod.dev/) (JavaScript).

> **Note:**
> 
>  If you need yes/no probabilities, single-select
> choices, or rubric scores with calibrated confidence and zero output tokens, use
> the [Gemini Decision 2](/docs/models/gemini-decision-2) model with the
> [Decisions API](/docs/decisions-api).

## Structured output examples {#structured-output-examples}

### Recipe Extractor {#recipe}

This example demonstrates how to extract structured data from text using basic
JSON Schema types like `object`, `array`, `string`, and `integer`.

Python

```python
from google import genai
from pydantic import BaseModel, Field
from typing import List, Optional

class Ingredient(BaseModel):
    name: str = Field(description="Name of the ingredient.")
    quantity: str = Field(description="Quantity of the ingredient, including units.")

class Recipe(BaseModel):
    recipe_name: str = Field(description="The name of the recipe.")
    prep_time_minutes: Optional[int] = Field(description="Optional time in minutes to prepare the recipe.")
    ingredients: List[Ingredient]
    instructions: List[str]

client = genai.Client()

prompt = """
Please extract the recipe from the following text.
The user wants to make delicious chocolate chip cookies.
They need 2 and 1/4 cups of all-purpose flour, 1 teaspoon of baking soda,
1 teaspoon of salt, 1 cup of unsalted butter (softened), 3/4 cup of granulated sugar,
3/4 cup of packed brown sugar, 1 teaspoon of vanilla extract, and 2 large eggs.
For the best part, they'll need 2 cups of semisweet chocolate chips.
First, preheat the oven to 375°F (190°C). Then, in a small bowl, whisk together the flour,
baking soda, and salt. In a large bowl, cream together the butter, granulated sugar, and brown sugar
until light and fluffy. Beat in the vanilla and eggs, one at a time. Gradually beat in the dry
ingredients until just combined. Finally, stir in the chocolate chips. Drop by rounded tablespoons
onto ungreased baking sheets and bake for 9 to 11 minutes.
"""

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input=prompt,
    response_format={
        "type": "text",
        "mime_type": "application/json",
        "schema": Recipe.model_json_schema()
    },
)

recipe = Recipe.model_validate_json(interaction.output_text)
print(recipe)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";
import * as z from "zod";

const recipeJsonSchema = {
  type: "object",
  properties: {
    recipe_name: {
      type: "string",
      description: "The name of the recipe."
    },
    prep_time_minutes: {
        type: "integer",
        description: "Optional time in minutes to prepare the recipe."
    },
    ingredients: {
      type: "array",
      items: {
        type: "object",
        properties: {
          name: { type: "string", description: "Name of the ingredient."},
          quantity: { type: "string", description: "Quantity of the ingredient, including units."}
        },
        required: ["name", "quantity"]
      }
    },
    instructions: {
      type: "array",
      items: { type: "string" }
    }
  },
  required: ["recipe_name", "ingredients", "instructions"]
};

const recipeSchema = z.fromJSONSchema(recipeJsonSchema);

const client = new GoogleGenAI({});

const prompt = `
Please extract the recipe from the following text.
The user wants to make delicious chocolate chip cookies.
They need 2 and 1/4 cups of all-purpose flour, 1 teaspoon of baking soda,
1 teaspoon of salt, 1 cup of unsalted butter (softened), 3/4 cup of granulated sugar,
3/4 cup of packed brown sugar, 1 teaspoon of vanilla extract, and 2 large eggs.
For the best part, they'll need 2 cups of semisweet chocolate chips.
First, preheat the oven to 375°F (190°C). Then, in a small bowl, whisk together the flour,
baking soda, and salt. In a large bowl, cream together the butter, granulated sugar, and brown sugar
until light and fluffy. Beat in the vanilla and eggs, one at a time. Gradually beat in the dry
ingredients until just combined. Finally, stir in the chocolate chips. Drop by rounded tablespoons
onto ungreased baking sheets and bake for 9 to 11 minutes.
`;

const interaction = await client.interactions.create({
  model: "gemini-4-hydrogen",
  input: prompt,
  response_format: {
    type: 'text',
    mime_type: 'application/json',
    schema: recipeJsonSchema
  },
});

const recipe = recipeSchema.parse(JSON.parse(interaction.output_text));
console.log(recipe);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.CreateModelInteractionResponseFormat;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.ResponseFormat;
import com.google.genai.gaos.models.interactions.TextResponseFormat;
import com.google.genai.gaos.models.interactions.TextResponseFormatMimeType;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();

Map<String, Object> ingredientProps = new HashMap<>();
Map<String, Object> nameProp = new HashMap<>();
nameProp.put("type", "string");
nameProp.put("description", "Name of the ingredient.");
ingredientProps.put("name", nameProp);

Map<String, Object> quantityProp = new HashMap<>();
quantityProp.put("type", "string");
quantityProp.put("description", "Quantity of the ingredient, including units.");
ingredientProps.put("quantity", quantityProp);

Map<String, Object> ingredientItemSchema = new HashMap<>();
ingredientItemSchema.put("type", "object");
ingredientItemSchema.put("properties", ingredientProps);
ingredientItemSchema.put("required", Arrays.asList("name", "quantity"));

Map<String, Object> properties = new HashMap<>();

Map<String, Object> recipeNameProp = new HashMap<>();
recipeNameProp.put("type", "string");
recipeNameProp.put("description", "The name of the recipe.");
properties.put("recipe_name", recipeNameProp);

Map<String, Object> prepTimeProp = new HashMap<>();
prepTimeProp.put("type", "integer");
prepTimeProp.put("description", "Optional time in minutes to prepare the recipe.");
properties.put("prep_time_minutes", prepTimeProp);

Map<String, Object> ingredientsProp = new HashMap<>();
ingredientsProp.put("type", "array");
ingredientsProp.put("items", ingredientItemSchema);
properties.put("ingredients", ingredientsProp);

Map<String, Object> instructionsProp = new HashMap<>();
instructionsProp.put("type", "array");
Map<String, Object> stringItem = new HashMap<>();
stringItem.put("type", "string");
instructionsProp.put("items", stringItem);
properties.put("instructions", instructionsProp);

Map<String, Object> recipeJsonSchema = new HashMap<>();
recipeJsonSchema.put("type", "object");
recipeJsonSchema.put("properties", properties);
recipeJsonSchema.put("required", Arrays.asList("recipe_name", "ingredients", "instructions"));

String prompt =
    "Please extract the recipe from the following text.\n"
        + "The user wants to make delicious chocolate chip cookies.\n"
        + "They need 2 and 1/4 cups of all-purpose flour, 1 teaspoon of baking soda,\n"
        + "1 teaspoon of salt, 1 cup of unsalted butter (softened), 3/4 cup of granulated sugar,\n"
        + "3/4 cup of packed brown sugar, 1 teaspoon of vanilla extract, and 2 large eggs.\n"
        + "For the best part, they'll need 2 cups of semisweet chocolate chips.\n"
        + "First, preheat the oven to 375°F (190°C). Then, in a small bowl, whisk together the flour,\n"
        + "baking soda, and salt. In a large bowl, cream together the butter, granulated sugar, and brown sugar\n"
        + "until light and fluffy. Beat in the vanilla and eggs, one at a time. Gradually beat in the dry\n"
        + "ingredients until just combined. Finally, stir in the chocolate chips. Drop by rounded tablespoons\n"
        + "onto ungreased baking sheets and bake for 9 to 11 minutes.";

CreateModelInteractionResponseFormat format =
    CreateModelInteractionResponseFormat.of(
        ResponseFormat.of(
            TextResponseFormat.builder()
                .mimeType(TextResponseFormatMimeType.APPLICATION_JSON)
                .schema(recipeJsonSchema)
                .build()));

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-4-hydrogen"))
        .input(InteractionsInput.of(prompt))
        .responseFormat(format)
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

System.out.println(interaction.outputText().orElse(""));
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    recipeJsonSchema := map[string]any{
        "type": "object",
        "properties": map[string]any{
            "recipe_name": map[string]any{
                "type":        "string",
                "description": "The name of the recipe.",
            },
            "prep_time_minutes": map[string]any{
                "type":        "integer",
                "description": "Optional time in minutes to prepare the recipe.",
            },
            "ingredients": map[string]any{
                "type": "array",
                "items": map[string]any{
                    "type": "object",
                    "properties": map[string]any{
                        "name": map[string]any{
                            "type":        "string",
                            "description": "Name of the ingredient.",
                        },
                        "quantity": map[string]any{
                            "type":        "string",
                            "description": "Quantity of the ingredient, including units.",
                        },
                    },
                    "required": []string{"name", "quantity"},
                },
            },
            "instructions": map[string]any{
                "type": "array",
                "items": map[string]any{
                    "type": "string",
                },
            },
        },
        "required": []string{"recipe_name", "ingredients", "instructions"},
    }

    prompt := `Please extract the recipe from the following text.
The user wants to make delicious chocolate chip cookies.
They need 2 and 1/4 cups of all-purpose flour, 1 teaspoon of baking soda,
1 teaspoon of salt, 1 cup of unsalted butter (softened), 3/4 cup of granulated sugar,
3/4 cup of packed brown sugar, 1 teaspoon of vanilla extract, and 2 large eggs.
For the best part, they'll need 2 cups of semisweet chocolate chips.
First, preheat the oven to 375°F (190°C). Then, in a small bowl, whisk together the flour,
baking soda, and salt. In a large bowl, cream together the butter, granulated sugar, and brown sugar
until light and fluffy. Beat in the vanilla and eggs, one at a time. Gradually beat in the dry
ingredients until just combined. Finally, stir in the chocolate chips. Drop by rounded tablespoons
onto ungreased baking sheets and bake for 9 to 11 minutes.`

    format := interactions.NewCreateModelInteractionResponseFormat(
        interactions.NewResponseFormat(interactions.TextResponseFormat{
            MimeType: interactions.TextResponseFormatMimeTypeApplicationJSON.ToPointer(),
            Schema:   recipeJsonSchema,
        }),
    )

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model:          interactions.Model("gemini-4-hydrogen"),
                Input:          interactions.NewInteractionsInput(prompt),
                ResponseFormat: &format,
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    fmt.Println(resp.Interaction.GetOutputText())
}
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var recipeJsonSchema = new Dictionary<string, object>
{
    ["type"] = "object",
    ["properties"] = new Dictionary<string, object>
    {
        ["recipe_name"] = new Dictionary<string, object>
        {
            ["type"] = "string",
            ["description"] = "The name of the recipe.",
        },
        ["prep_time_minutes"] = new Dictionary<string, object>
        {
            ["type"] = "integer",
            ["description"] = "Optional time in minutes to prepare the recipe.",
        },
        ["ingredients"] = new Dictionary<string, object>
        {
            ["type"] = "array",
            ["items"] = new Dictionary<string, object>
            {
                ["type"] = "object",
                ["properties"] = new Dictionary<string, object>
                {
                    ["name"] = new Dictionary<string, object>
                    {
                        ["type"] = "string",
                        ["description"] = "Name of the ingredient.",
                    },
                    ["quantity"] = new Dictionary<string, object>
                    {
                        ["type"] = "string",
                        ["description"] = "Quantity of the ingredient, including units.",
                    },
                },
                ["required"] = new List<string> { "name", "quantity" },
            },
        },
        ["instructions"] = new Dictionary<string, object>
        {
            ["type"] = "array",
            ["items"] = new Dictionary<string, object> { ["type"] = "string" },
        },
    },
    ["required"] = new List<string> { "recipe_name", "ingredients", "instructions" },
};

var prompt = """
    Please extract the recipe from the following text.
    The user wants to make delicious chocolate chip cookies.
    They need 2 and 1/4 cups of all-purpose flour, 1 teaspoon of baking soda,
    1 teaspoon of salt, 1 cup of unsalted butter (softened), 3/4 cup of granulated sugar,
    3/4 cup of packed brown sugar, 1 teaspoon of vanilla extract, and 2 large eggs.
    For the best part, they'll need 2 cups of semisweet chocolate chips.
    First, preheat the oven to 375°F (190°C). Then, in a small bowl, whisk together the flour,
    baking soda, and salt. In a large bowl, cream together the butter, granulated sugar, and brown sugar
    until light and fluffy. Beat in the vanilla and eggs, one at a time. Gradually beat in the dry
    ingredients until just combined. Finally, stir in the chocolate chips. Drop by rounded tablespoons
    onto ungreased baking sheets and bake for 9 to 11 minutes.
    """;

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr(prompt),
    ResponseFormat = CreateModelInteractionResponseFormat.CreateResponseFormat(
        ResponseFormat.CreateTextResponseFormat(new TextResponseFormat
        {
            MimeType = TextResponseFormatMimeType.ApplicationJson,
            Schema = recipeJsonSchema,
        })),
});

Console.WriteLine(response.Interaction?.OutputText);
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
    -H "x-goog-api-key: $GEMINI_API_KEY" \
    -H 'Content-Type: application/json' \
    -H "Api-Revision: 2026-05-20" \
    -d '{
      "model": "gemini-4-hydrogen",
      "input": "Please extract the recipe from the following text.\nThe user wants to make delicious chocolate chip cookies.\nThey need 2 and 1/4 cups of all-purpose flour, 1 teaspoon of baking soda,\n1 teaspoon of salt, 1 cup of unsalted butter (softened), 3/4 cup of granulated sugar,\n3/4 cup of packed brown sugar, 1 teaspoon of vanilla extract, and 2 large eggs.\nFor the best part, they will need 2 cups of semisweet chocolate chips.\nFirst, preheat the oven to 375°F (190°C). Then, in a small bowl, whisk together the flour,\nbaking soda, and salt. In a large bowl, cream together the butter, granulated sugar, and brown sugar\nuntil light and fluffy. Beat in the vanilla and eggs, one at a time. Gradually beat in the dry\ningredients until just combined. Finally, stir in the chocolate chips. Drop by rounded tablespoons\nonto ungreased baking sheets and bake for 9 to 11 minutes.",
      "response_format": {
        "type": "text",
        "mime_type": "application/json",
        "schema": {
          "type": "object",
          "properties": {
            "recipe_name": {
              "type": "string",
              "description": "The name of the recipe."
            },
            "prep_time_minutes": {
                "type": "integer",
                "description": "Optional time in minutes to prepare the recipe."
            },
            "ingredients": {
              "type": "array",
              "items": {
                "type": "object",
                "properties": {
                  "name": { "type": "string", "description": "Name of the ingredient."},
                  "quantity": { "type": "string", "description": "Quantity of the ingredient, including units."}
                },
                "required": ["name", "quantity"]
              }
            },
            "instructions": {
              "type": "array",
              "items": { "type": "string" }
            }
          },
          "required": ["recipe_name", "ingredients", "instructions"]
        }
      }
      }
    }'
```

**Example Response:**

```json
{
  "recipe_name": "Delicious Chocolate Chip Cookies",
  "ingredients": [
    { "name": "all-purpose flour", "quantity": "2 and 1/4 cups" },
    { "name": "baking soda", "quantity": "1 teaspoon" },
    { "name": "salt", "quantity": "1 teaspoon" },
    { "name": "unsalted butter (softened)", "quantity": "1 cup" },
    { "name": "granulated sugar", "quantity": "3/4 cup" },
    { "name": "packed brown sugar", "quantity": "3/4 cup" },
    { "name": "vanilla extract", "quantity": "1 teaspoon" },
    { "name": "large eggs", "quantity": "2" },
    { "name": "semisweet chocolate chips", "quantity": "2 cups" }
  ],
  "instructions": [
    "Preheat the oven to 375°F (190°C).",
    "In a small bowl, whisk together the flour, baking soda, and salt.",
    "In a large bowl, cream together the butter, granulated sugar, and brown sugar until light and fluffy.",
    "Beat in the vanilla and eggs, one at a time.",
    "Gradually beat in the dry ingredients until just combined.",
    "Stir in the chocolate chips.",
    "Drop by rounded tablespoons onto ungreased baking sheets and bake for 9 to 11 minutes."
  ]
}
```

### Content Moderation {#feedback}

This example showcases `anyOf` for conditional schemas and `enum` for
classification, allowing the output structure to vary based on the content.

Python

```python
from google import genai
from pydantic import BaseModel, Field
from typing import Union, Literal

class SpamDetails(BaseModel):
    reason: str = Field(description="The reason why the content is considered spam.")
    spam_type: Literal["phishing", "scam", "unsolicited promotion", "other"] = Field(description="The type of spam.")

class NotSpamDetails(BaseModel):
    summary: str = Field(description="A brief summary of the content.")
    is_safe: bool = Field(description="Whether the content is safe for all audiences.")

class ModerationResult(BaseModel):
    decision: Union[SpamDetails, NotSpamDetails]

client = genai.Client()

prompt = """
Please moderate the following content and provide a decision.
Content: 'Congratulations! You''ve won a free cruise to the Bahamas. Click here to claim your prize: www.definitely-not-a-scam.com'
"""

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input=prompt,
    response_format={
        "type": "text",
        "mime_type": "application/json",
        "schema": ModerationResult.model_json_schema()
    },
)

result = ModerationResult.model_validate_json(interaction.output_text)
print(result)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";
import * as z from "zod";

const moderationResultJsonSchema = {
  type: "object",
  properties: {
    decision: {
      anyOf: [
        {
          type: "object",
          title: "SpamDetails",
          description: "Details for content classified as spam.",
          properties: {
            reason: { type: "string", description: "The reason why the content is considered spam." },
            spam_type: { type: "string", enum: ["phishing", "scam", "unsolicited promotion", "other"], description: "The type of spam." }
          },
          required: ["reason", "spam_type"]
        },
        {
          type: "object",
          title: "NotSpamDetails",
          description: "Details for content classified as not spam.",
          properties: {
            summary: { type: "string", description: "A brief summary of the content." },
            is_safe: { type: "boolean", description: "Whether the content is safe for all audiences." }
          },
          required: ["summary", "is_safe"]
        }
      ]
    }
  },
  required: ["decision"]
};

const moderationResultSchema = z.fromJSONSchema(moderationResultJsonSchema);

const client = new GoogleGenAI({});

const prompt = `
Please moderate the following content and provide a decision.
Content: 'Congratulations! You''ve won a free cruise to the Bahamas. Click here to claim your prize: www.definitely-not-a-scam.com'
`;

const interaction = await client.interactions.create({
  model: "gemini-4-hydrogen",
  input: prompt,
  response_format: {
    type: 'text',
    mime_type: 'application/json',
    schema: moderationResultJsonSchema
  },
});

const result = moderationResultSchema.parse(JSON.parse(interaction.output_text));
console.log(result);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.CreateModelInteractionResponseFormat;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.ResponseFormat;
import com.google.genai.gaos.models.interactions.TextResponseFormat;
import com.google.genai.gaos.models.interactions.TextResponseFormatMimeType;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();

Map<String, Object> spamProps = new HashMap<>();
Map<String, Object> reasonProp = new HashMap<>();
reasonProp.put("type", "string");
reasonProp.put("description", "The reason why the content is considered spam.");
spamProps.put("reason", reasonProp);

Map<String, Object> spamTypeProp = new HashMap<>();
spamTypeProp.put("type", "string");
spamTypeProp.put("enum", Arrays.asList("phishing", "scam", "unsolicited promotion", "other"));
spamTypeProp.put("description", "The type of spam.");
spamProps.put("spam_type", spamTypeProp);

Map<String, Object> spamDetailsSchema = new HashMap<>();
spamDetailsSchema.put("type", "object");
spamDetailsSchema.put("title", "SpamDetails");
spamDetailsSchema.put("properties", spamProps);
spamDetailsSchema.put("required", Arrays.asList("reason", "spam_type"));

Map<String, Object> notSpamProps = new HashMap<>();
Map<String, Object> summaryProp = new HashMap<>();
summaryProp.put("type", "string");
summaryProp.put("description", "A brief summary of the content.");
notSpamProps.put("summary", summaryProp);

Map<String, Object> isSafeProp = new HashMap<>();
isSafeProp.put("type", "boolean");
isSafeProp.put("description", "Whether the content is safe for all audiences.");
notSpamProps.put("is_safe", isSafeProp);

Map<String, Object> notSpamDetailsSchema = new HashMap<>();
notSpamDetailsSchema.put("type", "object");
notSpamDetailsSchema.put("title", "NotSpamDetails");
notSpamDetailsSchema.put("properties", notSpamProps);
notSpamDetailsSchema.put("required", Arrays.asList("summary", "is_safe"));

Map<String, Object> decisionProp = new HashMap<>();
decisionProp.put("anyOf", Arrays.asList(spamDetailsSchema, notSpamDetailsSchema));

Map<String, Object> properties = new HashMap<>();
properties.put("decision", decisionProp);

Map<String, Object> moderationResultJsonSchema = new HashMap<>();
moderationResultJsonSchema.put("type", "object");
moderationResultJsonSchema.put("properties", properties);
moderationResultJsonSchema.put("required", Arrays.asList("decision"));

String prompt =
    "Please moderate the following content and provide a decision.\n"
        + "Content: 'Congratulations! You''ve won a free cruise to the Bahamas. Click here to claim your prize: www.definitely-not-a-scam.com'";

CreateModelInteractionResponseFormat format =
    CreateModelInteractionResponseFormat.of(
        ResponseFormat.of(
            TextResponseFormat.builder()
                .mimeType(TextResponseFormatMimeType.APPLICATION_JSON)
                .schema(moderationResultJsonSchema)
                .build()));

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-4-hydrogen"))
        .input(InteractionsInput.of(prompt))
        .responseFormat(format)
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

System.out.println(interaction.outputText().orElse(""));
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    spamDetailsSchema := map[string]any{
        "type":  "object",
        "title": "SpamDetails",
        "properties": map[string]any{
            "reason": map[string]any{
                "type":        "string",
                "description": "The reason why the content is considered spam.",
            },
            "spam_type": map[string]any{
                "type":        "string",
                "enum":        []string{"phishing", "scam", "unsolicited promotion", "other"},
                "description": "The type of spam.",
            },
        },
        "required": []string{"reason", "spam_type"},
    }

    notSpamDetailsSchema := map[string]any{
        "type":  "object",
        "title": "NotSpamDetails",
        "properties": map[string]any{
            "summary": map[string]any{
                "type":        "string",
                "description": "A brief summary of the content.",
            },
            "is_safe": map[string]any{
                "type":        "boolean",
                "description": "Whether the content is safe for all audiences.",
            },
        },
        "required": []string{"summary", "is_safe"},
    }

    moderationResultJsonSchema := map[string]any{
        "type": "object",
        "properties": map[string]any{
            "decision": map[string]any{
                "anyOf": []any{spamDetailsSchema, notSpamDetailsSchema},
            },
        },
        "required": []string{"decision"},
    }

    prompt := "Please moderate the following content and provide a decision.\n" +
        "Content: 'Congratulations! You've won a free cruise to the Bahamas. Click here to claim your prize: www.definitely-not-a-scam.com'"

    format := interactions.NewCreateModelInteractionResponseFormat(
        interactions.NewResponseFormat(interactions.TextResponseFormat{
            MimeType: interactions.TextResponseFormatMimeTypeApplicationJSON.ToPointer(),
            Schema:   moderationResultJsonSchema,
        }),
    )

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model:          interactions.Model("gemini-4-hydrogen"),
                Input:          interactions.NewInteractionsInput(prompt),
                ResponseFormat: &format,
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    fmt.Println(resp.Interaction.GetOutputText())
}
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var spamDetailsSchema = new Dictionary<string, object>
{
    ["type"] = "object",
    ["title"] = "SpamDetails",
    ["properties"] = new Dictionary<string, object>
    {
        ["reason"] = new Dictionary<string, object>
        {
            ["type"] = "string",
            ["description"] = "The reason why the content is considered spam.",
        },
        ["spam_type"] = new Dictionary<string, object>
        {
            ["type"] = "string",
            ["enum"] = new List<string> { "phishing", "scam", "unsolicited promotion", "other" },
            ["description"] = "The type of spam.",
        },
    },
    ["required"] = new List<string> { "reason", "spam_type" },
};

var notSpamDetailsSchema = new Dictionary<string, object>
{
    ["type"] = "object",
    ["title"] = "NotSpamDetails",
    ["properties"] = new Dictionary<string, object>
    {
        ["summary"] = new Dictionary<string, object>
        {
            ["type"] = "string",
            ["description"] = "A brief summary of the content.",
        },
        ["is_safe"] = new Dictionary<string, object>
        {
            ["type"] = "boolean",
            ["description"] = "Whether the content is safe for all audiences.",
        },
    },
    ["required"] = new List<string> { "summary", "is_safe" },
};

var moderationResultJsonSchema = new Dictionary<string, object>
{
    ["type"] = "object",
    ["properties"] = new Dictionary<string, object>
    {
        ["decision"] = new Dictionary<string, object>
        {
            ["anyOf"] = new List<object> { spamDetailsSchema, notSpamDetailsSchema },
        },
    },
    ["required"] = new List<string> { "decision" },
};

var prompt = """
    Please moderate the following content and provide a decision.
    Content: 'Congratulations! You've won a free cruise to the Bahamas. Click here to claim your prize: www.definitely-not-a-scam.com'
    """;

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = InteractionsInput.CreateStr(prompt),
    ResponseFormat = CreateModelInteractionResponseFormat.CreateResponseFormat(
        ResponseFormat.CreateTextResponseFormat(new TextResponseFormat
        {
            MimeType = TextResponseFormatMimeType.ApplicationJson,
            Schema = moderationResultJsonSchema,
        })),
});

Console.WriteLine(response.Interaction?.OutputText);
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
    -H "x-goog-api-key: $GEMINI_API_KEY" \
    -H 'Content-Type: application/json' \
    -H "Api-Revision: 2026-05-20" \
    -d '{
      "model": "gemini-4-hydrogen",
      "input": "Please moderate the following content and provide a decision.\nContent: '\''Congratulations! You have won a free cruise to the Bahamas. Click here to claim your prize: www.definitely-not-a-scam.com'\''",
      "response_format": {
        "type": "text",
        "mime_type": "application/json",
        "schema": {
          "type": "object",
          "properties": {
            "decision": {
              "anyOf": [
                {
                  "type": "object",
                  "title": "SpamDetails",
                  "description": "Details for content classified as spam.",
                  "properties": {
                    "reason": { "type": "string", "description": "The reason why the content is considered spam." },
                    "spam_type": { "type": "string", "enum": ["phishing", "scam", "unsolicited promotion", "other"], "description": "The type of spam." }
                  },
                  "required": ["reason", "spam_type"]
                },
                {
                  "type": "object",
                  "title": "NotSpamDetails",
                  "description": "Details for content classified as not spam.",
                  "properties": {
                    "summary": { "type": "string", "description": "A brief summary of the content." },
                    "is_safe": { "type": "boolean", "description": "Whether the content is safe for all audiences." }
                  },
                  "required": ["summary", "is_safe"]
                }
              ]
            }
          },
          "required": ["decision"]
        }
      }
      }
    }'
```

**Example Response:**

```json
{
  "decision": {
    "reason": "The content is an unsolicited prize notification attempting to trick the user into clicking a suspicious link.",
    "spam_type": "scam"
  }
}
```

### Recursive Structures {#recursive}

This example illustrates how to define a recursive schema such as an
organization chart.

Python

```python
from google import genai
from pydantic import BaseModel, Field
from typing import List

class Employee(BaseModel):
    """Represents an employee in an organization."""
    name: str
    employee_id: int
    reports: List["Employee"] = Field(
        default_factory=list,
        description="A list of employees reporting to this employee."
    )

client = genai.Client()

prompt = """
Generate an organization chart for a small team.
The manager is Alice, who manages Bob and Charlie. Bob manages David.
"""

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input=prompt,
    response_format={
        "type": "text",
        "mime_type": "application/json",
        "schema": Employee.model_json_schema()
    },
)

employee = Employee.model_validate_json(interaction.output_text)
print(employee)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";
import * as z from "zod";

const employeeJsonSchema = {
  type: "object",
  properties: {
    name: { type: "string" },
    employee_id: { type: "integer" },
    reports: {
      type: "array",
      description: "A list of employees reporting to this employee.",
      items: {
        "$ref": "#"
      }
    }
  },
  required: ["name", "employee_id", "reports"]
};

const employeeSchema = z.fromJSONSchema(employeeJsonSchema);

const client = new GoogleGenAI({});

const prompt = `
Generate an organization chart for a small team.
The manager is Alice, who manages Bob and Charlie. Bob manages David.
`;

const interaction = await client.interactions.create({
  model: "gemini-4-hydrogen",
  input: prompt,
  response_format: {
    type: 'text',
    mime_type: 'application/json',
    schema: employeeJsonSchema
  },
});

const employee = employeeSchema.parse(JSON.parse(interaction.output_text));
console.log(employee);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.CreateModelInteractionResponseFormat;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.ResponseFormat;
import com.google.genai.gaos.models.interactions.TextResponseFormat;
import com.google.genai.gaos.models.interactions.TextResponseFormatMimeType;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();

Map<String, Object> properties = new HashMap<>();

Map<String, Object> nameProp = new HashMap<>();
nameProp.put("type", "string");
properties.put("name", nameProp);

Map<String, Object> idProp = new HashMap<>();
idProp.put("type", "integer");
properties.put("employee_id", idProp);

Map<String, Object> reportsProp = new HashMap<>();
reportsProp.put("type", "array");
reportsProp.put("description", "A list of employees reporting to this employee.");
reportsProp.put("items", Collections.singletonMap("$ref", "#"));
properties.put("reports", reportsProp);

Map<String, Object> employeeJsonSchema = new HashMap<>();
employeeJsonSchema.put("type", "object");
employeeJsonSchema.put("properties", properties);
employeeJsonSchema.put("required", Arrays.asList("name", "employee_id", "reports"));

String prompt =
    "Generate an organization chart for a small team.\n"
        + "The manager is Alice, who manages Bob and Charlie. Bob manages David.";

CreateModelInteractionResponseFormat format =
    CreateModelInteractionResponseFormat.of(
        ResponseFormat.of(
            TextResponseFormat.builder()
                .mimeType(TextResponseFormatMimeType.APPLICATION_JSON)
                .schema(employeeJsonSchema)
                .build()));

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-4-hydrogen"))
        .input(InteractionsInput.of(prompt))
        .responseFormat(format)
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

System.out.println(interaction.outputText().orElse(""));
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    employeeJsonSchema := map[string]any{
        "type": "object",
        "properties": map[string]any{
            "name": map[string]any{
                "type": "string",
            },
            "employee_id": map[string]any{
                "type": "integer",
            },
            "reports": map[string]any{
                "type":        "array",
                "description": "A list of employees reporting to this employee.",
                "items": map[string]any{
                    "$ref": "#",
                },
            },
        },
        "required":

[The verbatim page text stops here, 39937 of 69419 characters in; re-fetching this URL returns the same split. What follows is a model-extracted summary, for your request, of the remaining 29482 characters.]
**Field name:** `response_format` (REST and JSON body; SDK parameters use the same name, e.g., `response_format=` in Python and `ResponseFormat` in Go and C#).

**Request shape:**

```json
{
  "model": "gemini-4-hydrogen",
  "input": "<your prompt>",
  "response_format": {
    "type": "text",
    "mime_type": "application/json",
    "schema": { "type": "object", "properties": { ... }, "required": [ ... ] }
  }
}
```

- `"type": "text"`
- `"mime_type": "application/json"`
- `"schema"`: a JSON Schema object (a subset of JSON Schema is supported)

**Response:** The page's example shows a JSON object matching the schema, such as `{"name": "Alice", "employee_id": 101, "reports": [...]}`. The SDK examples read it from `output_text` (Python and JavaScript) or `GetOutputText()` (Go). The page does not state the raw response field that holds this text.

**Streaming:** Set `"stream": true` (Python `stream=True`). Concatenate the `text` values from `step.delta` events to rebuild the JSON.

**Model availability:** This is a preview feature for Gemini 4 and Gemini 3 series models (for example, `gemini-4-hydrogen`, `gemini-4-carbon`, `gemini-3.8-flash`).

**Store or stateless use:** Not stated.
</fetched-web-content>
````

**Tool result:**

````
Fetched https://aistudio.google.com/api-reference/interactions-api/create-interaction from a non-preapproved source (HTTP 200 OK, text/markdown, 296983 characters, truncated to the first 39910, then a model-extracted summary of the rest; the final 157073 characters were not read — to read on, call WebFetch again with the same url and offset: 139910).
<fetched-web-content>
> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Creating an interaction

> **Note:**
> 
> You are viewing the beta version of the Interactions API. Endpoints are under `/v1beta/`. The stable [v1 version](/api-reference/interactions-api/create-interaction?api-version=v1) is also available.

`POST` `https://generativelanguage.googleapis.com/v1beta/interactions`

Creates a new interaction.

## Request Body {#request-body .hide-from-toc}

**model**: `ModelOption`

The name of the `Model` used for generating the interaction. **Required if `agent` is not provided.**

Possible values:

- `gemma-4-26b-a4b-it`: Gemma 4 26B A4B IT
- `gemma-4-31b-it`: Gemma 4 31B IT
- `gemini-flash-latest`: Latest release of Gemini Flash
- `gemini-flash-lite-latest`: Latest release of Gemini Flash-Lite
- `gemini-pro-latest`: Latest release of Gemini Pro
- `gemini-2.5-flash`: Our first hybrid reasoning model which supports a 1M token context window and has thinking budgets.
- `gemini-2.5-pro`: Our state-of-the-art multipurpose model, which excels at coding and complex reasoning tasks.
- `gemini-2.5-flash-lite`: Our smallest and most cost effective model, built for at scale usage.
- `gemini-3.5-flash-lite`: Gemini 3.5 Flash-Lite - Our fastest, most cost-effective 3.5 model for high-throughput execution.
- `gemini-2.5-flash-image`: Our native image generation model, optimized for speed, flexibility, and contextual understanding. Text input and output is priced the same as 2.5 Flash.
- `gemini-3-flash-preview`: Our most intelligent model built for speed, combining frontier intelligence with superior search and grounding.
- `gemini-3.1-pro-preview`: Our latest SOTA reasoning model with unprecedented depth and nuance, and powerful multimodal understanding and coding capabilities.
- `gemini-3.1-pro-preview-customtools`: Gemini 3.1 Pro Preview optimized for custom tool usage
- `gemini-3.1-flash-lite`: Our most cost-efficient model, optimized for high-volume agentic tasks, translation, and simple data processing.
- `gemini-3.1-flash-lite-image`: Gemini 3.1 Flash Lite Image.
- `gemini-3-pro-image`: Gemini 3 Pro Image
- `nano-banana-pro-preview`: Gemini 3 Pro Image Preview
- `gemini-3.1-flash-image`: Gemini 3.1 Flash Image.
- `gemini-nano-banana-2.1`: Gemini Nano Banana 2.1.
- `gemini-nano-banana-3`: Gemini Nano Banana 3.
- `gemini-3.1-flash-tts-preview`: Gemini 3.1 Flash TTS: Powerful, low-latency speech generation. Enjoy natural outputs, steerable prompts, and new expressive audio tags for precise narration control.
- `gemini-3.5-flash`: Gemini 3.5 Flash - Our earlier Flash model, built for speed and foundational performance across routine, high-throughput workloads.
- `gemini-3.6-flash`: Gemini 3.6 Flash - Our previous generation Flash model, balancing speed and multimodal capabilities across general agentic and everyday tasks.
- `gemini-3.7-flash`: Gemini 3.7 Flash - Our high-speed, efficient Flash model built for everyday coding, agentic tool use, and reliable multi-step execution.
- `gemini-3.8-flash`: Gemini 3.8 Flash - Our most intelligent Flash model, engineered for long-horizon software engineering, autonomous agents, and complex enterprise workflows.
- `gemini-4-argon`: Gemini 4 Argon - Our new frontier model, built to solve the hardest problems with depth and precision across real-world software engineering and knowledge work.
- `gemini-4-carbon`: Gemini 4 Carbon - Our most capable reasoning model, built for sustained agentic coding, multimodal knowledge work, scientific discovery, and cybersecurity defense.
- `gemini-4-hydrogen`: Gemini 4 Hydrogen - A model with frontier-level intelligence, built for fast, dependable execution across coding, agentic workflows, and multimodal knowledge work.
- `gemini-4-neon`: Gemini 4 Neon - Frontier-level intelligence with fast end-to-end task completion across complex software engineering, analytical, and science workflows.
- `gemini-3.8-flash-tts`: Gemini 3.8 Flash TTS - Flagship TTS model for Voice Design and dual-speaker screenplay control. Prompt custom vocal personas, direct line-by-line delivery, and add vocal bursts.
- `gemini-3.8-flash-lite-tts`: Gemini 3.8 Flash Lite TTS - High-speed and cost-efficient, ideal for rapid dubbing, media localization, and high-throughput voice agents. Direct replacement for gemini-3.1-flash-tts-preview.
- `gemini-3.5-transcribe`: Gemini 3.5 Transcribe - Low-latency speech-to-text model with utterance-based language detection, speaker diarization, word-level timestamps, and custom vocabulary biasing.
- `gemini-transcribe-1`: Gemini Transcribe 1 - Speech-to-text model for pre-recorded audio up to 8 hours with word-level timestamps, 8-speaker diarization, 1,000-term custom vocabulary, and Smart transcription.
- `lyria-3-clip-preview`: Our low-latency, music generation model optimized for high-fidelity audio clips and precise rhythmic control.
- `lyria-3-pro-preview`: Our advanced, full-song generative model with deep compositional understanding, optimized for precise structural control and complex transitions across diverse musical styles.
- `gemini-robotics-er-1.6-preview`: Gemini Robotics-ER 1.6 Preview
- `gemini-robotics-er-2-preview`: Gemini Robotics Embodied Reasoning 2 Preview
- `lyria-3.5`: Our previous-generation music generation model, optimized for full-length songs with complex structural coherence.
- `lyria-4`: Our next-generation music generation model for full-length songs with instrumental audio references and multi-turn editing.
- `gemini-omni-1.2-flash`: Gemini Omni 1.2 Flash - Our latest multimodal model for fast, conversational video generation, editing, and cinematic control.
- `gemini-omni-1.1-flash`: Our high-performance multimodal model designed for fast, conversational video generation, editing, and cinematic control.
- `gemini-omni-flash-preview`: Preview release of our multimodal model for conversational video generation, editing, and cinematic control.

**agent**: `AgentOption`

The name of the `Agent` used for generating the interaction. **Required if `model` is not provided.**

Possible values:

- `deep-research-preview-04-2026`: Gemini Deep Research Agent
- `deep-research-max-preview-04-2026`: Gemini Deep Research Max Agent
- `antigravity-preview-05-2026`: Use the Antigravity managed agent to perform multi-step tasks that require reasoning, file operations, and tool use.
- `antigravity-preview-09-2026`: Use the Antigravity managed agent to perform multi-step tasks that require reasoning, file operations, and tool use.

**input**: required [`Content`](/api-reference/interactions-api/create-interaction#Resource:Content) or [`Content`](/api-reference/interactions-api/create-interaction#Resource:Content) `array` or [`Step`](/api-reference/interactions-api/create-interaction#Resource:Step) `array` or `string`

The inputs for the interaction (common to both Model and Agent).

**generation_config**: `GenerationConfig`

**Model Configuration** Configuration parameters for the model interaction. *Alternative to `agent_config`. Only applicable when `model` is set.*

**seed**: `integer`

Seed used in decoding for reproducibility.

**stop_sequences**: `string array`

A list of character sequences that will stop output interaction.

**tool_choice**: [`ToolChoiceConfig`](/api-reference/interactions-api/create-interaction#Resource:ToolChoiceConfig) or `string enum`

The tool choice configuration.

**Possible Types:** {.api-ref-label}

**[ToolChoiceConfig](/api-reference/interactions-api/create-interaction#Resource:ToolChoiceConfig)**

The tool choice configuration containing allowed tools.

**allowed_tools**: `AllowedTools`

The allowed tools.

**mode**: `string enum`

The mode of the tool choice.

Possible values:

- `auto`: Auto tool choice.
- `any`: Any tool choice.
- `none`: No tool choice.
- `validated`: Validated tool choice.

**tools**: `string array`

The names of the allowed tools.

**string enum**

Possible values:

- `auto`: Auto tool choice.
- `any`: Any tool choice.
- `none`: No tool choice.
- `validated`: Validated tool choice.

**stream_function_call_arguments**: `boolean`

When true, the arguments of a single function call stream out in multiple `arguments_delta` pieces. Independent of the tool choice mode.

**thinking_level**: `ThinkingLevel`

The level of thought tokens that the model should generate.

Possible values:

- `minimal`: Little to no thinking.
- `low`: Low thinking level.
- `medium`: Medium thinking level.
- `high`: High thinking level.
- `xhigh`: Extra high thinking level, above `high`.

**thinking_summaries**: `ThinkingSummaries`

Whether to include thought summaries in the response.

Possible values:

- `auto`: Auto thinking summaries.
- `none`: No thinking summaries.

**max_output_tokens**: `integer`

The maximum number of tokens to include in the response.

**video_config**: `VideoConfig`

Configuration for video generation.

**task**: `string enum`

Optional task mode for video generation. If not specified, the model automatically determines the appropriate mode based on the provided text prompt and input media.

Possible values:

- `text_to_video`: Generates video solely from a text prompt.
- `image_to_video`: Generates video from one or two source images. The first image defines the starting frame, and the optional second image defines the ending frame.
- `reference_to_video`: Generates video using reference media (such as images, audio, or video).
- `edit`: Modifies an existing input video.
- `extend`: Extends an existing input video.

**transcription_config**: `TranscriptionConfig`

Optional. Configuration for speech recognition (transcription). If present, ASR is enabled.

**language_codes**: `string array`

Optional. BCP-47 language codes providing hints about the languages present in the audio. If omitted or empty, defaults to automatic language detection.

**custom_vocabulary**: `string array`

Optional. A list of custom vocabulary phrases to bias the speech recognition model toward recognizing specific terms.

**mode**: `TranscriptionMode` or `string enum`

Discriminated transcription mode options or enum.

**Possible Types:** {.api-ref-label}

**SmartTranscriptionMode**

Configuration for smart transcription mode.

**type**: required `object`

Value: `smart`

**source_text**: `string`

The source text to be edited or rewritten via voice instructions. When provided, the model performs voice-driven editing and outputs the finalized replacement text.

**VerbatimTranscriptionMode**

Configuration for verbatim transcription mode.

**type**: required `object`

Value: `verbatim`

**timestamp_granularities**: `string array`

Optional. The granularity of timestamps to include in the transcription output. Supported values: "word". If empty, no timestamps are generated.

**diarization_mode**: `string`

Optional. Configures speaker diarization. Supported values: "speaker".

**string enum**

Possible values:

- `verbatim`: Verbatim transcription mode.
- `smart`: Smart transcription mode.

**structured_speech_config**: `SpeakerConfig` or `SpeechConfig array`

Speech and multi-speaker configuration.

**Possible Types:** {.api-ref-label}

**SpeakerConfig**

Configuration for multi-speaker and speech generation.

**speakers**: `SpeechConfig array`

Individual speaker configurations.

**voice**: `string`

The voice of the speaker.

**language**: `string`

The language of the speech.

**speaker**: `string`

The speaker's name, it should match the speaker name given in the prompt.

**text_normalization**: `string enum`

Controls text normalization before speech synthesis.

Possible values:

- `auto`: Automatically determines whether to apply text normalization based on the model and speech mode.
- `enabled`: Enables text normalization for numbers, currencies, dates, and units.
- `disabled`: Disables text normalization for pre-normalized or phonetic inputs.

**SpeechConfig array**

The configuration for speech interaction.

**voice**: `string`

The voice of the speaker.

**language**: `string`

The language of the speech.

**speaker**: `string`

The speaker's name, it should match the speaker name given in the prompt.

**agent_config**: `AntigravityAgentConfig` or `DeepResearchAgentConfig` or `DynamicAgentConfig`

**Agent Configuration** Configuration for the agent. *Alternative to `generation_config`. Only applicable when `agent` is set.*

**Possible Types:** {.api-ref-label}

**AntigravityAgentConfig**

Configuration for the Antigravity agent runtime. Provides server-side control over the agent's execution environment and tool configuration.

**type**: required `object`

Value: `antigravity`

**model**: `string`

The model to use for agent reasoning.

**max_total_tokens**: `string`

Max total tokens for the agent run.

**DeepResearchAgentConfig**

Configuration for the Deep Research agent.

**type**: required `object`

Value: `deep-research`

**thinking_summaries**: `ThinkingSummaries`

Whether to include thought summaries in the response.

Possible values:

- `auto`: Auto thinking summaries.
- `none`: No thinking summaries.

**visualization**: `string enum`

Whether to include visualizations in the response.

Possible values:

- `off`: Do not include visualizations.
- `auto`: Automatically include visualizations.

**collaborative_planning**: `boolean`

Enables human-in-the-loop planning for the Deep Research agent. If set to true, the Deep Research agent will provide a research plan in its response. The agent will then proceed only if the user confirms the plan in the next turn.

**DynamicAgentConfig**

Configuration for dynamic agents.

**type**: required `object`

Value: `dynamic`

**cache_control**: `RequestCacheControl` or `string enum`

Input only. Request-level prefix caching controls for this turn. When omitted, the project or platform default applies. Not stored or inherited across `previous_interaction_id` turns.

**Possible Types:** {.api-ref-label}

**RequestCacheControl**

Request-level prefix caching controls.

**mode**: required `string enum`

Request-level prefix caching mode. Omitting `cache_control` applies the project or platform default.

Possible values:

- `off`: Disables all cache writes for this turn while still allowing cached-read lookups.

**string enum**

Possible values:

- `off`: Disables all cache writes for this turn while still allowing cached-read lookups.

**system_instruction**: `string`

System instruction for the interaction.

**tools**: [`Tool`](/api-reference/interactions-api/create-interaction#Resource:Tool) `array`

A list of tool declarations the model may call during interaction.

**response_format**: [`ResponseFormat`](/api-reference/interactions-api/create-interaction#Resource:ResponseFormat) or [`ResponseFormat`](/api-reference/interactions-api/create-interaction#Resource:ResponseFormat) `array`

Enforces that the generated response is a JSON object that complies with the JSON schema specified in this field.

**Possible Types:** {.api-ref-label}

**[ResponseFormat](/api-reference/interactions-api/create-interaction#Resource:ResponseFormat)**

**[ResponseFormat](/api-reference/interactions-api/create-interaction#Resource:ResponseFormat) array**

A list where each item is one of: `AudioResponseFormat`, `ImageResponseFormat`, `TextResponseFormat`, `VideoResponseFormat`.

**previous_interaction_id**: `string`

The ID of the previous interaction, if any.

**environment**: [`EnvironmentConfig`](/api-reference/interactions-api/create-interaction#Resource:EnvironmentConfig) or `string`

The environment configuration for the interaction. Can be an object specifying remote environment sources or a string referencing an existing environment ID.

**Possible Types:** {.api-ref-label}

**[EnvironmentConfig](/api-reference/interactions-api/create-interaction#Resource:EnvironmentConfig)**

Configuration for a custom environment.

**type**: required `object`

Value: `remote`

**sources**: `Source array`

**type**: `string enum`

Possible values:

- `gcs`: A Cloud Storage bucket.
- `inline`: Inline content.
- `repository`: A generic repository. The protocol prefix in the source URL identifies the provider (e.g., github://, gcs://).

**source**: `string`

The source of the environment. For Cloud Storage, this is the Cloud Storage path. For GitHub, this is the GitHub path.

**target**: `string`

Where the source should appear in the environment.

**content**: `string`

The inline content if `type` is `INLINE`.

**encoding**: `string`

Optional encoding for inline content (e.g. `base64`).

**network**: [`EnvironmentNetworkEgressAllowlist`](/api-reference/interactions-api/create-interaction#Resource:EnvironmentNetworkEgressAllowlist) or `string enum`

Network configuration for the environment.

**Possible Types:** {.api-ref-label}

**[EnvironmentNetworkEgressAllowlist](/api-reference/interactions-api/create-interaction#Resource:EnvironmentNetworkEgressAllowlist)**

Network egress configuration for the environment.

**allowlist**: `EgressRule array` or `string enum`

List of allowed domains and their configurations. Set to `"disabled"` to block all network egress.

**Possible Types:** {.api-ref-label}

**EgressRule array**

A single domain allowlist rule with optional header injection.

**domain**: required `string`

Domain to allow outbound requests to. Supports wildcards (e.g. '*.googleapis.com'). Use '*' to allow all domains.

**transform**: `object`

Headers to inject into requests matching this rule. Key: header name (e.g., "Authorization"). Value: header value (e.g., "Bearer your-token").

**credential**: `string`

Optional. Reference to a server-managed Credential resource by ID.

**string enum**

Possible values:

- `disabled`: All network egress is blocked.

**string enum**

Possible values:

- `disabled`: All network egress is blocked.

**environment_id**: `string`

Optional. The environment ID for the interaction. If specified, the request will update the existing environment instead of creating a new one; creation-only fields (`env` and `sources`) cannot be updated when resuming an existing environment.

**env**: `object` or `string`

Environment variables to set in the sandbox environment.

**Possible Types:** {.api-ref-label}

**string**

A direct string value.

**mode**: `string enum`

The compute lifecycle mode for this environment.

Possible values:

- `on_demand`: The compute lifecycle mode for this environment.
- `self_hosted`: The compute lifecycle mode for this environment.

**custom_config**: `object`

Optional. Arbitrary customer-defined JSON configuration passed through to the self-hosted environment poller. Only supported when `mode` is `SELF_HOSTED`.

**string**

A direct string value.

**service_tier**: `ServiceTier`

The service tier for the interaction.

Possible values:

- `flex`: Flex service tier.
- `standard`: Standard service tier.
- `priority`: Priority service tier.

**webhook_config**: `WebhookConfig`

Optional. Webhook configuration for receiving notifications when the interaction completes.

**uris**: `string array`

Optional. If set, these webhook URIs will be used for webhook events instead of the registered webhooks.

**user_metadata**: `object`

Optional. The user metadata that will be returned on each event emission to the webhooks.

**safety_settings**: `SafetySetting array`

Safety settings for the interaction.

**type**: required `HarmCategory`

The type of harm category to be blocked.

Possible values:

- `hate_speech`: Content that promotes violence or incites hatred against individuals or groups based on certain attributes.
- `dangerous_content`: Content that promotes, facilitates, or enables dangerous activities.
- `harassment`: Abusive, threatening, or content intended to bully, torment, or ridicule.
- `sexually_explicit`: Content that contains sexually explicit material.
- `jailbreak`: Prompts designed to bypass safety filters.

**threshold**: required `string enum`

The threshold for blocking content. If the harm probability exceeds this threshold, the content will be blocked.

Possible values:

- `block_low_and_above`: Block content with a low harm probability or higher.
- `block_medium_and_above`: Block content with a medium harm probability or higher.
- `block_only_high`: Block content with a high harm probability.
- `off`: Turn off the safety filter entirely.

**method**: `string enum`

Optional. The method for blocking content. If not specified, the default behavior is to use the probability score.

Possible values:

- `severity`: The harm block method uses both probability and severity scores.
- `probability`: The harm block method uses the probability score.

**labels**: `object`

The labels with user-defined metadata for the request. Label keys and values can be no longer than 63 characters (Unicode codepoints) and can only contain lowercase letters, numeric characters, underscores, and dashes. International characters are allowed. Label values are optional. Label keys must start with a letter.

**continuation_token**: `string`

Opaque token to resume a long decode. Output: set when status is REQUIRES_CONTINUATION and decoding can be resumed. Input: pass the latest token back unchanged when creating the next interaction to continue decoding.

**stream**: `boolean`

Input only. Whether the interaction will be streamed.

**store**: `boolean`

Input only. Whether to store the response and request for later retrieval.

**background**: `boolean`

Input only. Whether to run the model interaction in the background.

**Example request** {.example-heading}

Simple Request

REST

```sh
curl -X POST https://generativelanguage.googleapis.com/v1beta/interactions \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": "Hello, how are you?"
  }'
```

Python

```python
from google import genai

client = genai.Client()
interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="Hello, how are you?",
)
print(interaction.output_text)
```

JavaScript

```javascript
import {GoogleGenAI} from '@google/genai';

const ai = new GoogleGenAI({});
const interaction = await ai.interactions.create({
  model: 'gemini-4-hydrogen',
  input: 'Hello, how are you?',
});
console.log(interaction.output_text);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import com.google.genai.gaos.models.operations.CreateInteractionResponse;

Client client = new Client();
CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model("gemini-4-hydrogen")
        .input(InteractionsInput.of("Hello, how are you?"))
        .build();
CreateInteractionResponse response =
    client.interactions.create(CreateInteractionRequestBody.of(params));
Interaction interaction =
    response.interaction().orElseThrow(() -> new RuntimeException("No interaction returned"));
System.out.println(interaction.outputText().orElse(""));
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"
    "google.golang.org/genai"
    gaos_interactions "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    body := operations.NewCreateInteractionRequestBody(gaos_interactions.CreateModelInteraction{
        Model: gaos_interactions.Model("gemini-4-hydrogen"),
        Input: genai.Ptr(gaos_interactions.NewInteractionsInput("Hello, how are you?")),
    })

    res, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{Body: body})
    if err != nil {
        log.Fatal(err)
    }

    if res.Interaction != nil && res.Interaction.OutputText != nil {
        fmt.Println(*res.Interaction.OutputText)
    }
}
```

C#

```csharp
using System;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();
var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = "Hello, how are you?",
});
Console.WriteLine(response.Interaction?.OutputText);
```

Multi-turn

REST

```sh
curl -X POST https://generativelanguage.googleapis.com/v1beta/interactions \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": [
      { "type": "user_input", "content": [{ "type": "text", "text": "Hello!" }] },
      { "type": "model_output", "content": [{ "type": "text", "text": "Hi there! How can I help you today?" }] },
      { "type": "user_input", "content": [{ "type": "text", "text": "What is the capital of France?" }] }
    ]
  }'
```

Python

```python
from google import genai

client = genai.Client()
response = client.interactions.create(
    model="gemini-4-hydrogen",
    input=[
        {
            "type": "user_input",
            "content": [{"type": "text", "text": "Hello!"}],
        },
        {
            "type": "model_output",
            "content": [{
                "type": "text",
                "text": "Hi there! How can I help you today?",
            }],
        },
        {
            "type": "user_input",
            "content": [
                {"type": "text", "text": "What is the capital of France?"}
            ],
        },
    ],
)
print(response.output_text)
```

JavaScript

```javascript
import {GoogleGenAI} from '@google/genai';

const ai = new GoogleGenAI({});
const interaction = await ai.interactions.create({
  model: 'gemini-4-hydrogen',
  input: [
    {type: 'user_input', content: [{type: 'text', text: 'Hello'}]},
    {
      type: 'model_output',
      content: [
        {type: 'text', text: 'Hi there! How can I help you today?'},
      ],
    },
    {
      type: 'user_input',
      content: [{type: 'text', text: 'What is the capital of France?'}],
    },
  ],
});
console.log(interaction.output_text);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.ModelOutputStep;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.interactions.TextContent;
import com.google.genai.gaos.models.interactions.UserInputStep;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import com.google.genai.gaos.models.operations.CreateInteractionResponse;
import java.util.List;

Client client = new Client();
List<Step> conversation =
    List.of(
        UserInputStep.builder()
            .content(List.of(TextContent.builder().text("Hello!").build()))
            .build(),
        ModelOutputStep.builder()
            .content(
                List.of(
                    TextContent.builder().text("Hi there! How can I help you today?").build()))
            .build(),
        UserInputStep.builder()
            .content(
                List.of(TextContent.builder().text("What is the capital of France?").build()))
            .build());
CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model("gemini-4-hydrogen")
        .input(InteractionsInput.ofStep(conversation))
        .build();
CreateInteractionResponse response =
    client.interactions.create(CreateInteractionRequestBody.of(params));
Interaction interaction =
    response.interaction().orElseThrow(() -> new RuntimeException("No interaction returned"));
System.out.println(interaction.outputText().orElse(""));
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"
    "google.golang.org/genai"
    gaos_interactions "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    history := []gaos_interactions.Step{
        gaos_interactions.NewStep(gaos_interactions.UserInputStep{
            Content: []gaos_interactions.Content{
                gaos_interactions.NewContent(gaos_interactions.TextContent{
                    Text: "Hello!",
                }),
            },
        }),
        gaos_interactions.NewStep(gaos_interactions.ModelOutputStep{
            Content: []gaos_interactions.Content{
                gaos_interactions.NewContent(gaos_interactions.TextContent{
                    Text: "Hi there! How can I help you today?",
                }),
            },
        }),
        gaos_interactions.NewStep(gaos_interactions.UserInputStep{
            Content: []gaos_interactions.Content{
                gaos_interactions.NewContent(gaos_interactions.TextContent{
                    Text: "What is the capital of France?",
                }),
            },
        }),
    }

    body := operations.NewCreateInteractionRequestBody(gaos_interactions.CreateModelInteraction{
        Model: gaos_interactions.Model("gemini-4-hydrogen"),
        Input: genai.Ptr(gaos_interactions.NewInteractionsInput(history)),
    })

    res, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{Body: body})
    if err != nil {
        log.Fatal(err)
    }

    if res.Interaction != nil && res.Interaction.OutputText != nil {
        fmt.Println(*res.Interaction.OutputText)
    }
}
```

C#

```csharp
using System;
using System.Collections.Generic;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();
List<Step> history =
[
    new UserInputStep
    {
        Content = [new TextContent { Text = "Hello!" }],
    },
    new ModelOutputStep
    {
        Content = [new TextContent { Text = "Hi there! How can I help you today?" }],
    },
    new UserInputStep
    {
        Content = [new TextContent { Text = "What is the capital of France?" }],
    },
];

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = history,
});
Console.WriteLine(response.Interaction?.OutputText);
```

Image Input

REST

```sh
curl -X POST https://generativelanguage.googleapis.com/v1beta/interactions \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-4-hydrogen",
    "input": [
      {
        "type": "text",
        "text": "What is in this picture?"
      },
      {
        "type": "image",
        "data": "BASE64_ENCODED_IMAGE",
        "mime_type": "image/png"
      }
    ]
  }'
```

Python

```python
from google import genai

client = genai.Client()
response = client.interactions.create(
    model="gemini-4-hydrogen",
    input=[
        {"type": "text", "text": "What is in this picture?"},
        {
            "type": "image",
            "data": "BASE64_ENCODED_IMAGE",
            "mime_type": "image/png",
        },
    ],
)
print(response.output_text)
```

JavaScript

```javascript
import {GoogleGenAI} from '@google/genai';

const ai = new GoogleGenAI({});
const interaction = await ai.interactions.create({
  model: 'gemini-4-hydrogen',
  input: [
    {type: 'text', text: 'What is in this picture?'},
    {type: 'image', data: 'BASE64_ENCODED_IMAGE', mime_type: 'image/png'},
  ],
});
console.log(interaction.output_text);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.Content;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.ImageContent;
import com.google.genai.gaos.models.interactions.ImageContentMimeType;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.TextContent;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import com.google.genai.gaos.models.operations.CreateInteractionResponse;
import java.util.List;

Client client = new Client();
List<Content> content =
    List.of(
        TextContent.builder().text("What is in this picture?").build(),
        ImageContent.builder()
            .data("BASE64_ENCODED_IMAGE")
            .mimeType(ImageContentMimeType.IMAGE_PNG)
            .build());
CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model("gemini-4-hydrogen")
        .input(InteractionsInput.ofContent(content))
        .build();
CreateInteractionResponse response =
    client.interactions.create(CreateInteractionRequestBody.of(params));
Interaction interaction =
    response.interaction().orElseThrow(() -> new RuntimeException("No interaction returned"));
System.out.println(interaction.outputText().orElse(""));
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"
    "google.golang.org/genai"
    gaos_interactions "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    contents := []gaos_interactions.Content{
        gaos_interactions.NewContent(gaos_interactions.TextContent{
            Text: "What is in this picture?",
        }),
        gaos_interactions.NewContent(gaos_interactions.ImageContent{
            Data:     genai.Ptr("BASE64_ENCODED_IMAGE"),
            MimeType: gaos_interactions.ImageContentMimeTypeImagePng.ToPointer(),
        }),
    }

    body := operations.NewCreateInteractionRequestBody(gaos_interactions.CreateModelInteraction{
        Model: gaos_interactions.Model("gemini-4-hydrogen"),
        Input: genai.Ptr(gaos_interactions.NewInteractionsInput(contents)),
    })

    res, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{Body: body})
    if err != nil {
        log.Fatal(err)
    }

    if res.Interaction != nil && res.Interaction.OutputText != nil {
        fmt.Println(*res.Interaction.OutputText)
    }
}
```

C#

```csharp
using System;
using System.Collections.Generic;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();
var imageData = "BASE64_ENCODED_IMAGE";


List<Content> contents =
[
    new TextContent { Text = "What is in this picture?" },
    new ImageContent
    {
        Data = imageData,
        MimeType = ImageContentMimeType.ImagePng,
    },
];

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Input = contents,
});
Console.WriteLine(response.Interaction?.OutputText);
```

Function Calling

REST

```sh
curl -X POST https://generativelanguage.googleapis.com/v1beta/interactions \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-4-hydrogen",
    "tools": [
      {
        "type": "function",
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
          "type": "object",
          "properties": {
            "location": {
              "type": "string",
              "description": "The city and state, e.g. San Francisco, CA"
            }
          },
          "required": [
            "location"
          ]
        }
      }
    ],
    "input": "What is the weather like in Boston, MA?"
  }'
```

Python

```python
from google import genai

client = genai.Client()
response = client.interactions.create(
    model="gemini-4-hydrogen",
    tools=[{
        "type": "function",
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": (
                        "The city and state, e.g. San Francisco, CA"
                    ),
                }
            },
            "required": ["location"],
        },
    }],
    input="What is the weather like in Boston, MA?",
)
print(response.steps[-1])
```

JavaScript

```javascript
import {GoogleGenAI} from '@google/genai';

const ai = new GoogleGenAI({});
const interaction = await ai.interactions.create({
  model: 'gemini-4-hydrogen',
  tools: [
    {
      type: 'function',
      name: 'get_weather',
      description: 'Get the current weather in a given location',
      parameters: {
        type: 'object',
        properties: {
          location: {
            type: 'string',
            description: 'The city and state, e.g. San Francisco, CA',
          },
        },
        required: ['location'],
      },
    },
  ],
  input: 'What is the weather like in Boston, MA?',
});
console.log(interaction.steps.at(-1));
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import com.google.genai.gaos.models.operations.CreateInteractionResponse;
import java.util.List;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters =
    Map.of(
        "type", "object",
        "properties",
            Map.of(
                "location",
                Map.of(
                    "type", "string",
                    "description", "The city and state, e.g. San Francisco, CA")),
        "required", List.of("location"));
Function functionTool =
    Function.builder()
        .name("get_weather")
        .description("Get the current weather in a given location")
        .parameters(parameters)
        .build();
CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model("gemini-4-hydrogen")
        .tools(List.of(functionTool))
        .input(InteractionsInput.of("What is the weather like in Boston, MA?"))
        .build();
CreateInteractionResponse response =
    client.interactions.create(CreateInteractionRequestBody.of(params));
Interaction interaction =
    response.interaction().orElseThrow(() -> new RuntimeException("No interaction returned"));
List<Step> steps = interaction.steps().orElse(List.of());
if (!steps.isEmpty()) {
  System.out.println(steps.get(steps.size() - 1));
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"
    "google.golang.org/genai"
    gaos_interactions "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    function := gaos_interactions.Function{
        Name:        genai.Ptr("get_weather"),
        Description: genai.Ptr("Get the current weather in a given location"),
        Parameters: map[string]any{
            "type": "object",
         

[The verbatim page text stops here, 39910 of 296983 characters in; re-fetching this URL at the same offset returns the same split. What follows is a model-extracted summary, for your request, of the remaining 257073 characters (its final 157073 characters were not read at all).]
**Note:** The source text is truncated in the middle, so some requested details may be in the missing section. Items marked "not stated" do not appear in the visible content.

**Endpoint and auth**
- Method and URL: `POST https://generativelanguage.googleapis.com/v1beta/interactions`
- Auth header: `x-goog-api-key: $GEMINI_API_KEY`
- Content-Type: `application/json`
- Api-Revision or other version header: not stated (the version appears in the URL path, `v1beta`)

**Request body properties (seen in examples)**
- `model`: string, e.g., `gemini-4-hydrogen`
- `agent`: string, e.g., `deep-research-preview-04-2026` or `antigravity-preview-09-2026`, or a custom agent ID
- `input`: string, or array of content items
- `tools`: array of function declarations (`name`, `description`, `parameters`)
- `environment`: string (`"remote"`, or an environment ID), or object with `type` and `sources`
- `previous_interaction_id`: string
- `background`: boolean
- `system_instruction`: string
- `tool_choice`: `ToolChoiceConfig` object or string enum
- `generation_config`: object (see below)
- `cache_control`: `RequestCacheControl` object or string enum
- `response_format` / output schema: not stated
- `store`: not stated
- `stream`: not stated as a request field (the page says streaming returns SSE with `InteractionSseEvent` data)

**Input item shapes**
- Text: `{"type": "text", "text": "..."}`
- Document: `{"type": "document", "mime_type": "...", "data": "<base64>", "resolution": "low", "processing": {...}}`
- Document processing: `{"type": "static", "page_options": {"start_page", "end_page", "content_layers"}}` or `{"type": "static", "spreadsheet_options": {"sheet_index", "visible_cells", "content_layers"}}`
- Page `content_layers` values: `page_text`, `page_image`
- Spreadsheet `content_layers` values: `data`, `formulas`
- Function result, user turn, and thought step shapes: not stated

**generation_config and related fields**
- `thinking_level`: `minimal`, `low`, `medium`, `high`, `xhigh`
- `thinking_summaries`: `auto`, `none`
- `max_output_tokens`: integer
- `seed`: integer
- `stop_sequences`: string array
- `stream_function_call_arguments`: boolean
- `temperature`: not stated
- Full `generation_config` field list: not stated in visible content

**Tool choice values:** `auto`, `any`, `none`, `validated`

**Response: Interaction object**
- Fields: `id`, `status`, `created`, `updated`, `object` (`"interaction"`), `model` or `agent`, `environment_id`, `steps`, `usage`
- `status` values: `in_progress`, `requires_action`, `completed`, `failed`, `cancelled`, `incomplete`, `requires_continuation`
- Step types shown: `model_output` (with `content` array of text items) and `function_call` (with `name`, `arguments`, `id`)
- `output_text`: used in SDK examples; not shown as a raw JSON field in the examples

**Usage fields**
- `total_input_tokens`, `total_output_tokens`, `total_thought_tokens`, `total_cached_tokens`, `total_tool_use_tokens`, `total_tokens`
- `initial_input_tokens`
- `input_tokens_by_modality`: array of `{"modality", "tokens"}`

**Error response shape:** not stated
</fetched-web-content>
````

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/api-reference/interactions-api",
 "prompt": "Verbatim, please: the Step resource and every step type's exact fields (UserInputStep, ModelOutputStep, ThoughtStep with signature and summary, FunctionCallStep with id/name/arguments/signature, FunctionResultStep with call_id/name/result/is_error, etc.), the Error resource, the store field description, and any text about data retention or how long interactions are stored, and about previous_interaction_id requiring storage. Quote exact field names and sentences. Say \"not stated\" where absent.",
 "offset": 139929
}
```

**Tool call: `WebFetch`**

```json
{
 "url": "https://aistudio.google.com/api-reference/interactions-api/create-interaction",
 "prompt": "Verbatim, please: the Step resource definitions (function_call, function_result, thought, model_output, user_input) with exact field names, the error response shape, the store field description, and any note that previous_interaction_id needs stored interactions or that store false is not retained. Quote exact sentences. Say \"not stated\" where absent.",
 "offset": 139910
}
```

**Tool result:**

````
Fetched https://aistudio.google.com/api-reference/interactions-api from a non-preapproved source (HTTP 200 OK, text/markdown, 171070 characters, shown from character 139929).
<fetched-web-content>
utputStep**

```json
{
  "type": "model_output",
  "content": [
    {
      "type": "text",
      "text": "The capital of France is Paris."
    }
  ]
}
```

**ProcessingCallStep**

A server-initiated processing step for media analysis (e.g. video
understanding).

**id**: required `string`

A unique ID for this specific tool call.

**type**: required `object`

Value: `processing_call`

**signature**: `string`

A signature hash for backend validation.

**ProcessingResultStep**

The result of a server-initiated media processing step.

**call_id**: required `string`

ID to match the ID from the function call block.

**type**: required `object`

Value: `processing_result`

**signature**: `string`

A signature hash for backend validation.

**SystemInputStep**

A step representing mid-conversation developer instructions.

**type**: required `object`

Value: `system_input`

**content**: [`Content`](/api-reference/interactions-api#Resource:Content) `array`

The content of the system input step.

**added_tools**: [`Tool`](/api-reference/interactions-api#Resource:Tool) `array`

Optional. Tools dynamically added at this point in the conversation.

**removed_tools**: [`Tool`](/api-reference/interactions-api#Resource:Tool) `array`

Optional. Tools dynamically removed at this point in the conversation.

**Example**

**SystemInputStep**

```json
{
  "type": "system_input",
  "content": [
    {
      "type": "text",
      "text": "Respond in French."
    }
  ]
}
```

**ThoughtStep**

A thought step.

**type**: required `object`

Value: `thought`

**signature**: `string`

A signature hash for backend validation.

**summary**: [`Content`](/api-reference/interactions-api#Resource:Content) `array`

A summary of the thought.

**Example**

**ThoughtStep**

```json
{
  "type": "thought",
  "signature": "thought_sig_abcd1234",
  "summary": [
    {
      "type": "text",
      "text": "The model is searching Google for the capital of France."
    }
  ]
}
```

**ToolSearchCallStep**

Tool search call step.

**arguments**: required `ToolSearchCallStepArguments`

The arguments for tool search.

**function_names**: `string array`

List of function names to load explicitly.

**id**: required `string`

A unique ID for this specific tool call.

**type**: required `object`

Value: `tool_search_call`

**signature**: `string`

A signature hash for backend validation.

**ToolSearchResultStep**

Tool search result step.

**call_id**: required `string`

ID to match the ID from the function call block.

**type**: required `object`

Value: `tool_search_result`

**result**: [`Function`](/api-reference/interactions-api#Resource:Function) `array`

The retrieved function definitions.

**signature**: `string`

A signature hash for backend validation.

**UrlContextCallStep**

URL context call step.

**arguments**: required `UrlContextCallArguments`

The arguments to pass to the URL context.

**urls**: `string array`

The URLs to fetch.

**id**: required `string`

A unique ID for this specific tool call.

**type**: required `object`

Value: `url_context_call`

**signature**: `string`

A signature hash for backend validation.

**Example**

**UrlContextCallStep**

```json
{
  "type": "url_context_call",
  "arguments": {
    "urls": [
      "https://www.example.com"
    ]
  },
  "id": "url_call_10219"
}
```

**UrlContextResultStep**

URL context result step.

**result**: required `UrlContextResult array`

The results of the URL context.

**url**: `string`

The URL that was fetched.

**status**: `string enum`

The status of the URL retrieval.

Possible values:

- `success`: Url retrieval is successful.
- `error`: Url retrieval is failed due to error.
- `paywall`: Url retrieval is failed because the content is behind paywall.
- `unsafe`: Url retrieval is failed because the content is unsafe.

**call_id**: required `string`

ID to match the ID from the function call block.

**type**: required `object`

Value: `url_context_result`

**is_error**: `boolean`

Whether the URL context resulted in an error.

**signature**: `string`

A signature hash for backend validation.

**Example**

**UrlContextResultStep**

```json
{
  "type": "url_context_result",
  "call_id": "url_call_10219",
  "result": [
    {
      "title": "Example Domain",
      "url": "https://www.example.com",
      "snippet": "This domain is for use in illustrative examples in documents."
    }
  ]
}
```

**UserInputStep**

Input provided by the user.

**type**: required `object`

Value: `user_input`

**content**: [`Content`](/api-reference/interactions-api#Resource:Content) `array`

**Example**

**UserInputStep**

```json
{
  "type": "user_input",
  "content": [
    {
      "type": "text",
      "text": "What is the capital of France?"
    }
  ]
}
```

### EnvironmentConfig {#Resource:EnvironmentConfig}

Configuration for a custom environment.

**Properties:**

**type**: required `object`

Value: `remote`

**sources**: `Source array`

**type**: `string enum`

Possible values:

- `gcs`: A Cloud Storage bucket.
- `inline`: Inline content.
- `repository`: A generic repository. The protocol prefix in the source URL identifies the provider (e.g., github://, gcs://).

**source**: `string`

The source of the environment. For Cloud Storage, this is the Cloud Storage path. For GitHub, this is the GitHub path.

**target**: `string`

Where the source should appear in the environment.

**content**: `string`

The inline content if `type` is `INLINE`.

**encoding**: `string`

Optional encoding for inline content (e.g. `base64`).

**network**: [`EnvironmentNetworkEgressAllowlist`](/api-reference/interactions-api#Resource:EnvironmentNetworkEgressAllowlist) or `string enum`

Network configuration for the environment.

**Possible Types:** {.api-ref-label}

**[EnvironmentNetworkEgressAllowlist](/api-reference/interactions-api#Resource:EnvironmentNetworkEgressAllowlist)**

Network egress configuration for the environment.

**allowlist**: `EgressRule array` or `string enum`

List of allowed domains and their configurations. Set to `"disabled"` to block all network egress.

**Possible Types:** {.api-ref-label}

**EgressRule array**

A single domain allowlist rule with optional header injection.

**domain**: required `string`

Domain to allow outbound requests to. Supports wildcards (e.g. '*.googleapis.com'). Use '*' to allow all domains.

**transform**: `object`

Headers to inject into requests matching this rule. Key: header name (e.g., "Authorization"). Value: header value (e.g., "Bearer your-token").

**credential**: `string`

Optional. Reference to a server-managed Credential resource by ID.

**string enum**

Possible values:

- `disabled`: All network egress is blocked.

**string enum**

Possible values:

- `disabled`: All network egress is blocked.

**environment_id**: `string`

Optional. The environment ID for the interaction. If specified, the request will update the existing environment instead of creating a new one; creation-only fields (`env` and `sources`) cannot be updated when resuming an existing environment.

**env**: `object` or `string`

Environment variables to set in the sandbox environment.

**Possible Types:** {.api-ref-label}

**string**

A direct string value.

**mode**: `string enum`

The compute lifecycle mode for this environment.

Possible values:

- `on_demand`: The compute lifecycle mode for this environment.
- `self_hosted`: The compute lifecycle mode for this environment.

**custom_config**: `object`

Optional. Arbitrary customer-defined JSON configuration passed through to the self-hosted environment poller. Only supported when `mode` is `SELF_HOSTED`.

**Example**

Inline Sources

```json
{
  "type": "remote",
  "sources": [
    {
      "type": "inline",
      "content": "You are a data analyst. Always include visualizations and export results as PDF.",
      "target": ".agents/AGENTS.md"
    },
    {
      "type": "inline",
      "content": "---\nname: slide-maker\ndescription: Create HTML slide decks\n---\n# Slide Maker\n\nWhen asked to create a presentation:\n1. Analyze the input data\n2. Create an HTML slide deck with reveal.js\n3. Save to /workspace/output/slides.html",
      "target": ".agents/skills/slide-maker/SKILL.md"
    }
  ]
}
```

External Sources

```json
{
  "type": "remote",
  "sources": [
    {
      "type": "repository",
      "source": "https://github.com/my-org/my-skills.git",
      "target": ".agents/skills"
    },
    {
      "type": "gcs",
      "source": "gs://my-bucket/my-folder",
      "target": "/workspace/data"
    }
  ]
}
```

Network Allowlist

```json
{
  "type": "remote",
  "network": {
    "allowlist": [
      {
        "domain": "pypi.org"
      },
      {
        "domain": "*.github.com"
      }
    ]
  }
}
```

Proxy Credentials

```json
{
  "type": "remote",
  "network": {
    "allowlist": [
      {
        "domain": "api.github.com",
        "transform": {
          "Authorization": "Bearer YOUR_GITHUB_TOKEN"
        }
      }
    ]
  }
}
```

### EnvironmentNetworkEgressAllowlist {#Resource:EnvironmentNetworkEgressAllowlist}

Network egress configuration for the environment.

**Properties:**

**allowlist**: `EgressRule array` or `string enum`

List of allowed domains and their configurations. Set to `"disabled"` to block all network egress.

**Possible Types:** {.api-ref-label}

**EgressRule array**

A single domain allowlist rule with optional header injection.

**domain**: required `string`

Domain to allow outbound requests to. Supports wildcards (e.g. '*.googleapis.com'). Use '*' to allow all domains.

**transform**: `object`

Headers to inject into requests matching this rule. Key: header name (e.g., "Authorization"). Value: header value (e.g., "Bearer your-token").

**credential**: `string`

Optional. Reference to a server-managed Credential resource by ID.

**string enum**

Possible values:

- `disabled`: All network egress is blocked.

**Example**

**Network Allowlist**

```json
{
  "allowlist": [
    {
      "domain": "github.com",
      "transform": [
        {
          "Authorization": "Bearer your-token"
        }
      ]
    },
    {
      "domain": "*.googleapis.com"
    }
  ]
}
```

### ToolChoiceConfig {#Resource:ToolChoiceConfig}

The tool choice configuration containing allowed tools.

**Properties:**

**allowed_tools**: `AllowedTools`

The allowed tools.

**mode**: `string enum`

The mode of the tool choice.

Possible values:

- `auto`: Auto tool choice.
- `any`: Any tool choice.
- `none`: No tool choice.
- `validated`: Validated tool choice.

**tools**: `string array`

The names of the allowed tools.

**Example**

```json
{
  "allowed_tools": {
    "mode": "any",
    "tools": [
      "my_tool"
    ]
  }
}
```

### AudioContent {#Resource:AudioContent}

An audio content block.

**Properties:**

**type**: required `object`

Value: `audio`

**data**: `string`

The audio content.

**uri**: `string`

The URI of the audio.

**channels**: `integer`

The number of audio channels.

**sample_rate**: `integer`

The sample rate of the audio.

**processing**: `AudioMediaProcessing` or `string enum`

How the model processes this audio for understanding.

**Possible Types:** {.api-ref-label}

**AudioMediaProcessing**

**type**: required `object`

Value: `static`

**start_offset**: `string`

Optional. Segment start time, relative to the start of the audio stream. Specified as a decimal number of seconds followed by an 's' suffix, e.g., "10.5s". Must be non-negative.

**end_offset**: `string`

Optional. Segment end time, relative to the start of the audio stream. Specified as a decimal number of seconds followed by an 's' suffix, e.g., "30s". Must be positive and greater than `start_offset` if `start_offset` is set.

**string enum**

Possible values:

- `static`: All audio placed in context.

**mime_type**: `string enum`

The mime type of the audio.

Possible values:

- `audio/wav`: WAV audio format
- `audio/mp3`: MP3 audio format
- `audio/aiff`: AIFF audio format
- `audio/aac`: AAC audio format
- `audio/ogg`: OGG audio format
- `audio/flac`: FLAC audio format
- `audio/mpeg`: MPEG audio format
- `audio/m4a`: M4A audio format
- `audio/l16`: L16 audio format
- `audio/opus`: OPUS audio format
- `audio/alaw`: ALAW audio format
- `audio/mulaw`: MULAW audio format
- `audio/webm`: WEBM audio format

**Example**

**Audio**

```json
{
  "type": "audio",
  "data": "BASE64_ENCODED_AUDIO",
  "mime_type": "audio/wav"
}
```

### DocumentContent {#Resource:DocumentContent}

A document content block.

**Properties:**

**type**: required `object`

Value: `document`

**data**: `string`

The document content.

**uri**: `string`

The URI of the document.

**resolution**: `MediaResolution`

The resolution of the media. Applicable when PAGE_IMAGE is selected in content_layers.

Possible values:

- `low`: Low resolution.
- `medium`: Medium resolution.
- `high`: High resolution.
- `ultra_high`: Ultra high resolution.

**processing**: `DocumentMediaProcessing` or `string enum`

How the model processes this document for understanding.

**Possible Types:** {.api-ref-label}

**DocumentMediaProcessing**

**type**: required `object`

Value: `static`

**page_options**: `PageProcessingOptions`

Options for paginated documents. Only valid for paginated document MIME types (e.g. PDF, Office documents, and presentations).

**start_page**: `integer`

Optional. 1-indexed start page, inclusive.

**end_page**: `integer`

Optional. 1-indexed end page, inclusive. Must be >= `start_page` if `start_page` is set.

**content_layers**: `string enum array`

Optional. Content layers to extract from a paginated document.

Possible values:

- `page_image`: A rendered image of the page.
- `page_text`: The text of the page.

**spreadsheet_options**: `SpreadsheetProcessingOptions`

Options for spreadsheets. Only valid for spreadsheet MIME types (.xlsx, .xls, .ods).

**visible_cells**: `string`

Optional. The range of cells to extract, in A1 notation (e.g. "A1:D10"). If not set, the full occupied area of the sheet is used.

**sheet_index**: `integer`

Optional. The 1-indexed index of the sheet to extract, in workbook order. If not set, all sheets are extracted.

**content_layers**: `string enum array`

Optional. Content layers to extract from a spreadsheet.

Possible values:

- `visual`: A rendered image of the sheet.
- `data`: Cell values, merges, and formats.
- `formulas`: Formula expressions and their computed results.

**string enum**

Possible values:

- `static`: All extracted pages placed in context.

**mime_type**: `string enum`

The mime type of the document.

Possible values:

- `application/pdf`: PDF document format
- `text/csv`: CSV document format
- `application/vnd.openxmlformats-officedocument.presentationml.presentation`: PPTX presentation format
- `application/vnd.ms-powerpoint`: PPT presentation format
- `application/vnd.oasis.opendocument.presentation`: ODP presentation format
- `application/vnd.openxmlformats-officedocument.wordprocessingml.document`: DOCX document format
- `application/msword`: DOC document format
- `application/vnd.openxmlformats-officedocument.wordprocessingml.template`: DOTX document template format
- `application/vnd.oasis.opendocument.text`: ODT document format
- `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`: XLSX spreadsheet format
- `application/vnd.ms-excel`: XLS spreadsheet format
- `application/vnd.oasis.opendocument.spreadsheet`: ODS spreadsheet format

**Example**

**Document**

```json
{
  "type": "document",
  "data": "BASE64_ENCODED_DOCUMENT",
  "mime_type": "application/pdf"
}
```

### Function {#Resource:Function}

A tool that can be used by the model.

**Properties:**

**type**: required `object`

Value: `function`

**name**: `string`

The name of the function.

**description**: `string`

A description of the function.

**parameters**: `object`

The JSON Schema for the function's parameters. Supports a subset of JSON Schema. `minLength`, `maxLength`, `minProperties`, `maxProperties`, `uniqueItems`, `contains`, `minContains`, and `maxContains` are ignored and not enforced.

**defer_loading**: `boolean`

If true, the function's loading is deferred.

**short_description**: `string`

A brief description of the function, shown to the model as a short summary of functions with `defer_loading` set to true.

**Example**

REST

```sh
curl -X POST https://generativelanguage.googleapis.com/v1beta/interactions \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-4-hydrogen",
    "tools": [{
      "type": "function",
      "name": "get_weather",
      "description": "Get the current weather in a given location",
      "parameters": {
        "type": "object",
        "properties": {
          "location": {
            "type": "string",
            "description": "The city and state, e.g. San Francisco, CA"
          }
        },
        "required": ["location"]
      }
    }],
    "input": "What is the weather like in Boston, MA?"
  }'
```

Python

```python
from google import genai

client = genai.Client()
response = client.interactions.create(
    model="gemini-4-hydrogen",
    tools=[{
        "type": "function",
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": (
                        "The city and state, e.g. San Francisco, CA"
                    ),
                }
            },
            "required": ["location"],
        },
    }],
    input="What is the weather like in Boston?",
)
print(response.steps[-1])
```

JavaScript

```javascript
import {GoogleGenAI} from '@google/genai';

const ai = new GoogleGenAI({});
const interaction = await ai.interactions.create({
  model: 'gemini-4-hydrogen',
  tools: [
    {
      type: 'function',
      name: 'get_weather',
      description: 'Get the current weather in a given location',
      parameters: {
        type: 'object',
        properties: {
          location: {
            type: 'string',
            description: 'The city and state, e.g. San Francisco, CA',
          },
        },
        required: ['location'],
      },
    },
  ],
  input: 'What is the weather like in Boston?',
});
console.log(interaction.steps.at(-1));
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import com.google.genai.gaos.models.operations.CreateInteractionResponse;
import java.util.List;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters =
    Map.of(
        "type", "object",
        "properties",
            Map.of(
                "location",
                Map.of(
                    "type", "string",
                    "description", "The city and state, e.g. San Francisco, CA")),
        "required", List.of("location"));
Function functionTool =
    Function.builder()
        .name("get_weather")
        .description("Get the current weather in a given location")
        .parameters(parameters)
        .build();
CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model("gemini-4-hydrogen")
        .tools(List.of(functionTool))
        .input(InteractionsInput.of("What is the weather like in Boston?"))
        .build();
CreateInteractionResponse response =
    client.interactions.create(CreateInteractionRequestBody.of(params));
Interaction interaction =
    response.interaction().orElseThrow(() -> new RuntimeException("No interaction returned"));
List<Step> steps = interaction.steps().orElse(List.of());
if (!steps.isEmpty()) {
  System.out.println(steps.get(steps.size() - 1));
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"
    "google.golang.org/genai"
    gaos_interactions "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    function := gaos_interactions.Function{
        Name:        genai.Ptr("get_weather"),
        Description: genai.Ptr("Get the current weather in a given location"),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "location": map[string]any{
                    "type":        "string",
                    "description": "The city and state, e.g. San Francisco, CA",
                },
            },
            "required": []string{"location"},
        },
    }

    tool := gaos_interactions.NewTool(function)

    body := operations.NewCreateInteractionRequestBody(gaos_interactions.CreateModelInteraction{
        Model: gaos_interactions.Model("gemini-4-hydrogen"),
        Input: genai.Ptr(gaos_interactions.NewInteractionsInput("What is the weather like in Boston, MA?")),
        Tools: []gaos_interactions.Tool{tool},
    })

    req := operations.CreateInteractionRequest{
        Body: body,
    }

    res, err := client.Interactions.Create(ctx, req)
    if err != nil {
        log.Fatal(err)
    }

    if res.Interaction != nil {
        for _, step := range res.Interaction.Steps {
            if step.FunctionCallStep != nil {
                fmt.Println("Function Call:", step.FunctionCallStep.Name)
                fmt.Println("Arguments:", step.FunctionCallStep.Arguments)
            }
        }
    }
}
```

C#

```csharp
using System;
using System.Collections.Generic;
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();
var function = new Function
{
    Name = "get_weather",
    Description = "Get the current weather in a given location",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["location"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "The city and state, e.g. San Francisco, CA",
            },
        },
        ["required"] = new[] { "location" },
    },
};

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Tools = [function],
    Input = "What is the weather like in Boston?",
});

foreach (var step in response.Interaction?.Steps ?? [])
{
    if (step.FunctionCallStep is { } call)
    {
        Console.WriteLine($"Function Call: {call.Name}");
        Console.WriteLine($"Arguments: {JsonSerializer.Serialize(call.Arguments)}");
    }
}
```

### ImageContent {#Resource:ImageContent}

An image content block.

**Properties:**

**type**: required `object`

Value: `image`

**data**: `string`

The image content.

**uri**: `string`

The URI of the image.

**resolution**: `MediaResolution`

The resolution of the media.

Possible values:

- `low`: Low resolution.
- `medium`: Medium resolution.
- `high`: High resolution.
- `ultra_high`: Ultra high resolution.

**annotations**: `ImageAnnotation array`

Metadata and annotations for this image.

**Possible Types:** {.api-ref-label}

**ImageMetadata**

Metadata describing how the model uses an input image.

**type**: required `object`

Value: `image_metadata`

**reference_type**: `string enum`

How the model uses this image.

Possible values:

- `base_image`: The image to edit; the mask is applied to it. At most one per turn. If no image is marked, the model selects the image to edit.
- `mask`: A mask over the base image. White pixels mark the area to edit. Exactly one per masked edit; must match the base image's size.

**ImageUrlCitation**

A URL citation annotation.

**type**: required `object`

Value: `url_citation`

**url**: `string`

The URL.

**title**: `string`

The title of the URL.

**image_url**: `string`

The URL of the image from the source used for grounding.

**mime_type**: `string enum`

The mime type of the image.

Possible values:

- `image/png`: PNG image format
- `image/jpeg`: JPEG image format
- `image/webp`: WebP image format
- `image/heic`: HEIC image format
- `image/heif`: HEIF image format
- `image/gif`: GIF image format
- `image/bmp`: BMP image format
- `image/tiff`: TIFF image format

**Example**

**Image**

```json
{
  "type": "image",
  "data": "BASE64_ENCODED_IMAGE",
  "mime_type": "image/png"
}
```

### TextContent {#Resource:TextContent}

A text content block.

**Properties:**

**text**: required `string`

The text content.

**type**: required `object`

Value: `text`

**annotations**: `Annotation array`

Citation information for model-generated content.

**Possible Types:** {.api-ref-label}

**FileCitation**

A file citation annotation.

**type**: required `object`

Value: `file_citation`

**document_uri**: `string`

The URI of the file.

**file_name**: `string`

The name of the file.

**source**: `string`

Source attributed for a portion of the text.

**custom_metadata**: `object`

User provided metadata about the retrieved context.

**page_number**: `integer`

Page number of the cited document, if applicable.

**media_id**: `string`

Media ID in-case of image citations, if applicable.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**PlaceCitation**

A place citation annotation.

**type**: required `object`

Value: `place_citation`

**place_id**: `string`

The ID of the place, in `places/{place_id}` format.

**name**: `string`

Title of the place.

**url**: `string`

URI reference of the place.

**review_snippets**: `ReviewSnippet array`

Snippets of reviews that are used to generate answers about the features of a given place in Google Maps.

**title**: `string`

Title of the review.

**url**: `string`

A link that corresponds to the user review on Google Maps.

**review_id**: `string`

The ID of the review snippet.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**SpeechAnnotation**

Speech annotation for text content.

**type**: required `object`

Value: `speech_metadata`

**speaker**: `string`

The speaker to associate with this turn.

**style**: `string`

Style instruction for the speech synthesis.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**UrlCitation**

A URL citation annotation.

**type**: required `object`

Value: `url_citation`

**url**: `string`

The URL.

**title**: `string`

The title of the URL.

**image_url**: `string`

The URL of the image from the source used for grounding.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**WordInfo**

Word-level ASR annotation for transcription output. Carries the word text, optional timing, and optional speaker attribution.

**type**: required `object`

Value: `word_info`

**text**: `string`

The transcribed word.

**start_offset**: `string`

Start offset in time of the word relative to the start of the audio. Present when timestamp_granularities contains "word".

**end_offset**: `string`

End offset in time of the word relative to the start of the audio. Present when timestamp_granularities contains "word".

**speaker**: `string`

Optional. Speaker label for this word (e.g. "spk_1", "spk_2"). Present when diarization_mode is set in TranscriptionConfig.

**language_code**: `string`

Optional. Represents the [IETF BCP-47](https://en.wikipedia.org/wiki/IETF_language_tag) language code of the detected language for this word or segment (e.g. "en", "es"). Populated automatically in `verbatim` transcription mode.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**Example**

**Text**

```json
{
  "type": "text",
  "text": "Hello, how are you?"
}
```

### VideoContent {#Resource:VideoContent}

A video content block.

**Properties:**

**type**: required `object`

Value: `video`

**data**: `string`

The video content.

**uri**: `string`

The URI of the video.

**resolution**: `MediaResolution`

The resolution of the media.

Possible values:

- `low`: Low resolution.
- `medium`: Medium resolution.
- `high`: High resolution.
- `ultra_high`: Ultra high resolution.

**processing**: `MediaProcessing` or `string enum`

How the model processes this video for understanding.

**Possible Types:** {.api-ref-label}

**MediaProcessing**

**type**: required `object`

Value: `static`

**start_offset**: `string`

Optional. Segment start time. Specified as a decimal number of seconds followed by an 's' suffix, e.g., "10.5s". Must be non-negative.

**end_offset**: `string`

Optional. Segment end time. Specified as a decimal number of seconds followed by an 's' suffix, e.g., "30s". Must be non-negative and greater than `start_offset` if `start_offset` is set.

**fps**: `number`

Optional. Video frame-rate sampling density.

**content_layers**: `string enum array`

Optional. Content layers to extract from the video.

Possible values:

- `frames`: Frames of the video.
- `audio`: Audio of the video.
- `transcript`: Transcript of the audio track.

**string enum**

Possible values:

- `static`: Fixed-rate frame extraction. All frames placed in context.
- `agentic`: Model-driven dynamic navigation.
- `auto`: The server picks STATIC or AGENTIC for each video based on its duration. Short videos are processed statically and long videos agentically.

**name**: `string`

A user-defined name for this content block. Can be referenced by the model in the final response.

**mime_type**: `string enum`

The mime type of the video.

Possible values:

- `video/mp4`: MP4 video format
- `video/mpeg`: MPEG video format
- `video/mpg`: MPG video format
- `video/mov`: MOV video format
- `video/avi`: AVI video format
- `video/x-flv`: FLV video format
- `video/webm`: WebM video format
- `video/wmv`: WMV video format
- `video/3gpp`: 3GPP video format

**Example**

**Video**

```json
{
  "type": "video",
  "uri": "https://www.youtube.com/watch?v=9hE5-98ZeCg"
}
```


</fetched-web-content>
````

**Tool result:**

````
Fetched https://aistudio.google.com/api-reference/interactions-api/create-interaction from a non-preapproved source (HTTP 200 OK, text/markdown, 296983 characters, truncated to the first 39910 from character 139910, then a model-extracted summary of the rest; the final 17163 characters were not read — to read on, call WebFetch again with the same url and offset: 279820).
<fetched-web-content>
nteger`

Number of tokens in the cached part of the prompt (the cached content).

**cached_tokens_by_modality**: `ModalityTokens array`

A breakdown of cached token usage by modality.

**modality**: `ResponseModality`

The modality associated with the token count.

Possible values:

- `text`: Indicates the model should return text.
- `image`: Indicates the model should return images.
- `audio`: Indicates the model should return audio.
- `video`: Indicates the model should return video.
- `document`: Indicates the model should return documents.

**tokens**: `integer`

Number of tokens for the modality.

**total_output_tokens**: `integer`

Total number of tokens across all the generated responses.

**output_tokens_by_modality**: `ModalityTokens array`

A breakdown of output token usage by modality.

**modality**: `ResponseModality`

The modality associated with the token count.

Possible values:

- `text`: Indicates the model should return text.
- `image`: Indicates the model should return images.
- `audio`: Indicates the model should return audio.
- `video`: Indicates the model should return video.
- `document`: Indicates the model should return documents.

**tokens**: `integer`

Number of tokens for the modality.

**total_tool_use_tokens**: `integer`

Number of tokens present in tool-use prompt(s).

**tool_use_tokens_by_modality**: `ModalityTokens array`

A breakdown of tool-use token usage by modality.

**modality**: `ResponseModality`

The modality associated with the token count.

Possible values:

- `text`: Indicates the model should return text.
- `image`: Indicates the model should return images.
- `audio`: Indicates the model should return audio.
- `video`: Indicates the model should return video.
- `document`: Indicates the model should return documents.

**tokens**: `integer`

Number of tokens for the modality.

**total_thought_tokens**: `integer`

Number of tokens of thoughts for thinking models.

**total_tokens**: `integer`

Total token count for the interaction request (prompt + responses + other internal tokens).

**grounding_tool_count**: `GroundingToolCount array`

Grounding tool count.

**type**: `string enum`

The grounding tool type associated with the count.

Possible values:

- `google_search`: Grounding with Google Web Search and Image Search, & Web Grounding for Enterprise.
- `google_maps`: Grounding with Google Maps.

**count**: `integer`

The number of grounding tool counts.

**response_format**: [`ResponseFormat`](/api-reference/interactions-api/create-interaction#Resource:ResponseFormat) or [`ResponseFormat`](/api-reference/interactions-api/create-interaction#Resource:ResponseFormat) `array`

Enforces that the generated response is a JSON object that complies with the JSON schema specified in this field.

**Possible Types:** {.api-ref-label}

**[ResponseFormat](/api-reference/interactions-api/create-interaction#Resource:ResponseFormat)**

**[ResponseFormat](/api-reference/interactions-api/create-interaction#Resource:ResponseFormat) array**

A list where each item is one of: `AudioResponseFormat`, `ImageResponseFormat`, `TextResponseFormat`, `VideoResponseFormat`.

**previous_interaction_id**: `string`

The ID of the previous interaction, if any.

**environment**: [`EnvironmentConfig`](/api-reference/interactions-api/create-interaction#Resource:EnvironmentConfig) or `string`

The environment configuration for the interaction. Can be an object specifying remote environment sources or a string referencing an existing environment ID.

**Possible Types:** {.api-ref-label}

**[EnvironmentConfig](/api-reference/interactions-api/create-interaction#Resource:EnvironmentConfig)**

Configuration for a custom environment.

**type**: required `object`

Value: `remote`

**sources**: `Source array`

**type**: `string enum`

Possible values:

- `gcs`: A Cloud Storage bucket.
- `inline`: Inline content.
- `repository`: A generic repository. The protocol prefix in the source URL identifies the provider (e.g., github://, gcs://).

**source**: `string`

The source of the environment. For Cloud Storage, this is the Cloud Storage path. For GitHub, this is the GitHub path.

**target**: `string`

Where the source should appear in the environment.

**content**: `string`

The inline content if `type` is `INLINE`.

**encoding**: `string`

Optional encoding for inline content (e.g. `base64`).

**network**: [`EnvironmentNetworkEgressAllowlist`](/api-reference/interactions-api/create-interaction#Resource:EnvironmentNetworkEgressAllowlist) or `string enum`

Network configuration for the environment.

**Possible Types:** {.api-ref-label}

**[EnvironmentNetworkEgressAllowlist](/api-reference/interactions-api/create-interaction#Resource:EnvironmentNetworkEgressAllowlist)**

Network egress configuration for the environment.

**allowlist**: `EgressRule array` or `string enum`

List of allowed domains and their configurations. Set to `"disabled"` to block all network egress.

**Possible Types:** {.api-ref-label}

**EgressRule array**

A single domain allowlist rule with optional header injection.

**domain**: required `string`

Domain to allow outbound requests to. Supports wildcards (e.g. '*.googleapis.com'). Use '*' to allow all domains.

**transform**: `object`

Headers to inject into requests matching this rule. Key: header name (e.g., "Authorization"). Value: header value (e.g., "Bearer your-token").

**credential**: `string`

Optional. Reference to a server-managed Credential resource by ID.

**string enum**

Possible values:

- `disabled`: All network egress is blocked.

**string enum**

Possible values:

- `disabled`: All network egress is blocked.

**environment_id**: `string`

Optional. The environment ID for the interaction. If specified, the request will update the existing environment instead of creating a new one; creation-only fields (`env` and `sources`) cannot be updated when resuming an existing environment.

**env**: `object` or `string`

Environment variables to set in the sandbox environment.

**Possible Types:** {.api-ref-label}

**string**

A direct string value.

**mode**: `string enum`

The compute lifecycle mode for this environment.

Possible values:

- `on_demand`: The compute lifecycle mode for this environment.
- `self_hosted`: The compute lifecycle mode for this environment.

**custom_config**: `object`

Optional. Arbitrary customer-defined JSON configuration passed through to the self-hosted environment poller. Only supported when `mode` is `SELF_HOSTED`.

**string**

A direct string value.

**environment_id**: `string`

Output only. The environment ID for the interaction. Only populated if environment config is set in the request.

**service_tier**: `ServiceTier`

The service tier for the interaction.

Possible values:

- `flex`: Flex service tier.
- `standard`: Standard service tier.
- `priority`: Priority service tier.

**webhook_config**: `WebhookConfig`

Optional. Webhook configuration for receiving notifications when the interaction completes.

**uris**: `string array`

Optional. If set, these webhook URIs will be used for webhook events instead of the registered webhooks.

**user_metadata**: `object`

Optional. The user metadata that will be returned on each event emission to the webhooks.

**safety_settings**: `SafetySetting array`

Safety settings for the interaction.

**type**: required `HarmCategory`

The type of harm category to be blocked.

Possible values:

- `hate_speech`: Content that promotes violence or incites hatred against individuals or groups based on certain attributes.
- `dangerous_content`: Content that promotes, facilitates, or enables dangerous activities.
- `harassment`: Abusive, threatening, or content intended to bully, torment, or ridicule.
- `sexually_explicit`: Content that contains sexually explicit material.
- `jailbreak`: Prompts designed to bypass safety filters.

**threshold**: required `string enum`

The threshold for blocking content. If the harm probability exceeds this threshold, the content will be blocked.

Possible values:

- `block_low_and_above`: Block content with a low harm probability or higher.
- `block_medium_and_above`: Block content with a medium harm probability or higher.
- `block_only_high`: Block content with a high harm probability.
- `off`: Turn off the safety filter entirely.

**method**: `string enum`

Optional. The method for blocking content. If not specified, the default behavior is to use the probability score.

Possible values:

- `severity`: The harm block method uses both probability and severity scores.
- `probability`: The harm block method uses the probability score.

**labels**: `object`

The labels with user-defined metadata for the request. Label keys and values can be no longer than 63 characters (Unicode codepoints) and can only contain lowercase letters, numeric characters, underscores, and dashes. International characters are allowed. Label values are optional. Label keys must start with a letter.

**errors**: `Error array`

Output only. Diagnostic faults / platform errors recorded on the interaction.

**code**: `string`

A URI that identifies the error type.

**message**: `string`

A human-readable error message.

**continuation_token**: `string`

Opaque token to resume a long decode. Output: set when status is REQUIRES_CONTINUATION and decoding can be resumed. Input: pass the latest token back unchanged when creating the next interaction to continue decoding.

**stream**: `boolean`

Input only. Whether the interaction will be streamed.

**store**: `boolean`

Input only. Whether to store the response and request for later retrieval.

**background**: `boolean`

Input only. Whether to run the model interaction in the background.

**agent**: `AgentOption`

The name of the `Agent` used for generating the interaction.

Possible values:

- `deep-research-preview-04-2026`: Gemini Deep Research Agent
- `deep-research-max-preview-04-2026`: Gemini Deep Research Max Agent
- `antigravity-preview-05-2026`: Use the Antigravity managed agent to perform multi-step tasks that require reasoning, file operations, and tool use.
- `antigravity-preview-09-2026`: Use the Antigravity managed agent to perform multi-step tasks that require reasoning, file operations, and tool use.

**agent_config**: `AntigravityAgentConfig` or `DeepResearchAgentConfig` or `DynamicAgentConfig`

Configuration parameters for the agent interaction.

**Possible Types:** {.api-ref-label}

**AntigravityAgentConfig**

Configuration for the Antigravity agent runtime. Provides server-side control over the agent's execution environment and tool configuration.

**type**: required `object`

Value: `antigravity`

**model**: `string`

The model to use for agent reasoning.

**max_total_tokens**: `string`

Max total tokens for the agent run.

**DeepResearchAgentConfig**

Configuration for the Deep Research agent.

**type**: required `object`

Value: `deep-research`

**thinking_summaries**: `ThinkingSummaries`

Whether to include thought summaries in the response.

Possible values:

- `auto`: Auto thinking summaries.
- `none`: No thinking summaries.

**visualization**: `string enum`

Whether to include visualizations in the response.

Possible values:

- `off`: Do not include visualizations.
- `auto`: Automatically include visualizations.

**collaborative_planning**: `boolean`

Enables human-in-the-loop planning for the Deep Research agent. If set to true, the Deep Research agent will provide a research plan in its response. The agent will then proceed only if the user confirms the plan in the next turn.

**DynamicAgentConfig**

Configuration for dynamic agents.

**type**: required `object`

Value: `dynamic`

**max_total_tokens**: `string`

Max total tokens for the agent run.

**Example**

```json
{
  "created": "2025-12-04T15:01:45Z",
  "id": "v1_ChdXS0l4YWZXTk9xbk0xZThQczhEcmlROBIXV0tJeGFmV05PcW5NMWU4UHM4RHJpUTg",
  "model": "gemini-4-hydrogen",
  "object": "interaction",
  "status": "completed",
  "steps": [
    {
      "type": "model_output",
      "content": [
        {
          "type": "text",
          "text": "Hello! I'm doing well, functioning as expected. Thank you for asking! How are you doing today?"
        }
      ]
    }
  ],
  "updated": "2025-12-04T15:01:45Z",
  "usage": {
    "input_tokens_by_modality": [
      {
        "modality": "text",
        "tokens": 7
      }
    ],
    "total_cached_tokens": 0,
    "total_input_tokens": 7,
    "total_output_tokens": 23,
    "total_thought_tokens": 49,
    "total_tokens": 79,
    "total_tool_use_tokens": 0
  }
}
```

## Data Models {#data-models .hide-from-toc}

### Content {#Resource:Content .hide-from-toc}

The content of the response.

**Polymorphic Types:**

**[AudioContent](/api-reference/interactions-api/create-interaction#Resource:AudioContent)**

An audio content block.

**type**: required `object`

Value: `audio`

**data**: `string`

The audio content.

**uri**: `string`

The URI of the audio.

**channels**: `integer`

The number of audio channels.

**sample_rate**: `integer`

The sample rate of the audio.

**processing**: `AudioMediaProcessing` or `string enum`

How the model processes this audio for understanding.

**Possible Types:** {.api-ref-label}

**AudioMediaProcessing**

**type**: required `object`

Value: `static`

**start_offset**: `string`

Optional. Segment start time, relative to the start of the audio stream. Specified as a decimal number of seconds followed by an 's' suffix, e.g., "10.5s". Must be non-negative.

**end_offset**: `string`

Optional. Segment end time, relative to the start of the audio stream. Specified as a decimal number of seconds followed by an 's' suffix, e.g., "30s". Must be positive and greater than `start_offset` if `start_offset` is set.

**string enum**

Possible values:

- `static`: All audio placed in context.

**mime_type**: `string enum`

The mime type of the audio.

Possible values:

- `audio/wav`: WAV audio format
- `audio/mp3`: MP3 audio format
- `audio/aiff`: AIFF audio format
- `audio/aac`: AAC audio format
- `audio/ogg`: OGG audio format
- `audio/flac`: FLAC audio format
- `audio/mpeg`: MPEG audio format
- `audio/m4a`: M4A audio format
- `audio/l16`: L16 audio format
- `audio/opus`: OPUS audio format
- `audio/alaw`: ALAW audio format
- `audio/mulaw`: MULAW audio format
- `audio/webm`: WEBM audio format

**Example**

**Audio**

```json
{
  "type": "audio",
  "data": "BASE64_ENCODED_AUDIO",
  "mime_type": "audio/wav"
}
```

**[DocumentContent](/api-reference/interactions-api/create-interaction#Resource:DocumentContent)**

A document content block.

**type**: required `object`

Value: `document`

**data**: `string`

The document content.

**uri**: `string`

The URI of the document.

**resolution**: `MediaResolution`

The resolution of the media. Applicable when PAGE_IMAGE is selected in content_layers.

Possible values:

- `low`: Low resolution.
- `medium`: Medium resolution.
- `high`: High resolution.
- `ultra_high`: Ultra high resolution.

**processing**: `DocumentMediaProcessing` or `string enum`

How the model processes this document for understanding.

**Possible Types:** {.api-ref-label}

**DocumentMediaProcessing**

**type**: required `object`

Value: `static`

**page_options**: `PageProcessingOptions`

Options for paginated documents. Only valid for paginated document MIME types (e.g. PDF, Office documents, and presentations).

**start_page**: `integer`

Optional. 1-indexed start page, inclusive.

**end_page**: `integer`

Optional. 1-indexed end page, inclusive. Must be >= `start_page` if `start_page` is set.

**content_layers**: `string enum array`

Optional. Content layers to extract from a paginated document.

Possible values:

- `page_image`: A rendered image of the page.
- `page_text`: The text of the page.

**spreadsheet_options**: `SpreadsheetProcessingOptions`

Options for spreadsheets. Only valid for spreadsheet MIME types (.xlsx, .xls, .ods).

**visible_cells**: `string`

Optional. The range of cells to extract, in A1 notation (e.g. "A1:D10"). If not set, the full occupied area of the sheet is used.

**sheet_index**: `integer`

Optional. The 1-indexed index of the sheet to extract, in workbook order. If not set, all sheets are extracted.

**content_layers**: `string enum array`

Optional. Content layers to extract from a spreadsheet.

Possible values:

- `visual`: A rendered image of the sheet.
- `data`: Cell values, merges, and formats.
- `formulas`: Formula expressions and their computed results.

**string enum**

Possible values:

- `static`: All extracted pages placed in context.

**mime_type**: `string enum`

The mime type of the document.

Possible values:

- `application/pdf`: PDF document format
- `text/csv`: CSV document format
- `application/vnd.openxmlformats-officedocument.presentationml.presentation`: PPTX presentation format
- `application/vnd.ms-powerpoint`: PPT presentation format
- `application/vnd.oasis.opendocument.presentation`: ODP presentation format
- `application/vnd.openxmlformats-officedocument.wordprocessingml.document`: DOCX document format
- `application/msword`: DOC document format
- `application/vnd.openxmlformats-officedocument.wordprocessingml.template`: DOTX document template format
- `application/vnd.oasis.opendocument.text`: ODT document format
- `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`: XLSX spreadsheet format
- `application/vnd.ms-excel`: XLS spreadsheet format
- `application/vnd.oasis.opendocument.spreadsheet`: ODS spreadsheet format

**Example**

**Document**

```json
{
  "type": "document",
  "data": "BASE64_ENCODED_DOCUMENT",
  "mime_type": "application/pdf"
}
```

**[ImageContent](/api-reference/interactions-api/create-interaction#Resource:ImageContent)**

An image content block.

**type**: required `object`

Value: `image`

**data**: `string`

The image content.

**uri**: `string`

The URI of the image.

**resolution**: `MediaResolution`

The resolution of the media.

Possible values:

- `low`: Low resolution.
- `medium`: Medium resolution.
- `high`: High resolution.
- `ultra_high`: Ultra high resolution.

**annotations**: `ImageAnnotation array`

Metadata and annotations for this image.

**Possible Types:** {.api-ref-label}

**ImageMetadata**

Metadata describing how the model uses an input image.

**type**: required `object`

Value: `image_metadata`

**reference_type**: `string enum`

How the model uses this image.

Possible values:

- `base_image`: The image to edit; the mask is applied to it. At most one per turn. If no image is marked, the model selects the image to edit.
- `mask`: A mask over the base image. White pixels mark the area to edit. Exactly one per masked edit; must match the base image's size.

**ImageUrlCitation**

A URL citation annotation.

**type**: required `object`

Value: `url_citation`

**url**: `string`

The URL.

**title**: `string`

The title of the URL.

**image_url**: `string`

The URL of the image from the source used for grounding.

**mime_type**: `string enum`

The mime type of the image.

Possible values:

- `image/png`: PNG image format
- `image/jpeg`: JPEG image format
- `image/webp`: WebP image format
- `image/heic`: HEIC image format
- `image/heif`: HEIF image format
- `image/gif`: GIF image format
- `image/bmp`: BMP image format
- `image/tiff`: TIFF image format

**Example**

**Image**

```json
{
  "type": "image",
  "data": "BASE64_ENCODED_IMAGE",
  "mime_type": "image/png"
}
```

**[TextContent](/api-reference/interactions-api/create-interaction#Resource:TextContent)**

A text content block.

**text**: required `string`

The text content.

**type**: required `object`

Value: `text`

**annotations**: `Annotation array`

Citation information for model-generated content.

**Possible Types:** {.api-ref-label}

**FileCitation**

A file citation annotation.

**type**: required `object`

Value: `file_citation`

**document_uri**: `string`

The URI of the file.

**file_name**: `string`

The name of the file.

**source**: `string`

Source attributed for a portion of the text.

**custom_metadata**: `object`

User provided metadata about the retrieved context.

**page_number**: `integer`

Page number of the cited document, if applicable.

**media_id**: `string`

Media ID in-case of image citations, if applicable.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**PlaceCitation**

A place citation annotation.

**type**: required `object`

Value: `place_citation`

**place_id**: `string`

The ID of the place, in `places/{place_id}` format.

**name**: `string`

Title of the place.

**url**: `string`

URI reference of the place.

**review_snippets**: `ReviewSnippet array`

Snippets of reviews that are used to generate answers about the features of a given place in Google Maps.

**title**: `string`

Title of the review.

**url**: `string`

A link that corresponds to the user review on Google Maps.

**review_id**: `string`

The ID of the review snippet.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**SpeechAnnotation**

Speech annotation for text content.

**type**: required `object`

Value: `speech_metadata`

**speaker**: `string`

The speaker to associate with this turn.

**style**: `string`

Style instruction for the speech synthesis.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**UrlCitation**

A URL citation annotation.

**type**: required `object`

Value: `url_citation`

**url**: `string`

The URL.

**title**: `string`

The title of the URL.

**image_url**: `string`

The URL of the image from the source used for grounding.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**WordInfo**

Word-level ASR annotation for transcription output. Carries the word text, optional timing, and optional speaker attribution.

**type**: required `object`

Value: `word_info`

**text**: `string`

The transcribed word.

**start_offset**: `string`

Start offset in time of the word relative to the start of the audio. Present when timestamp_granularities contains "word".

**end_offset**: `string`

End offset in time of the word relative to the start of the audio. Present when timestamp_granularities contains "word".

**speaker**: `string`

Optional. Speaker label for this word (e.g. "spk_1", "spk_2"). Present when diarization_mode is set in TranscriptionConfig.

**language_code**: `string`

Optional. Represents the [IETF BCP-47](https://en.wikipedia.org/wiki/IETF_language_tag) language code of the detected language for this word or segment (e.g. "en", "es"). Populated automatically in `verbatim` transcription mode.

**start_index**: `integer`

Start of segment of the response that is attributed to this source. Index indicates the start of the segment, measured in bytes.

**end_index**: `integer`

End of the attributed segment, exclusive.

**Example**

**Text**

```json
{
  "type": "text",
  "text": "Hello, how are you?"
}
```

**[VideoContent](/api-reference/interactions-api/create-interaction#Resource:VideoContent)**

A video content block.

**type**: required `object`

Value: `video`

**data**: `string`

The video content.

**uri**: `string`

The URI of the video.

**resolution**: `MediaResolution`

The resolution of the media.

Possible values:

- `low`: Low resolution.
- `medium`: Medium resolution.
- `high`: High resolution.
- `ultra_high`: Ultra high resolution.

**processing**: `MediaProcessing` or `string enum`

How the model processes this video for understanding.

**Possible Types:** {.api-ref-label}

**MediaProcessing**

**type**: required `object`

Value: `static`

**start_offset**: `string`

Optional. Segment start time. Specified as a decimal number of seconds followed by an 's' suffix, e.g., "10.5s". Must be non-negative.

**end_offset**: `string`

Optional. Segment end time. Specified as a decimal number of seconds followed by an 's' suffix, e.g., "30s". Must be non-negative and greater than `start_offset` if `start_offset` is set.

**fps**: `number`

Optional. Video frame-rate sampling density.

**content_layers**: `string enum array`

Optional. Content layers to extract from the video.

Possible values:

- `frames`: Frames of the video.
- `audio`: Audio of the video.
- `transcript`: Transcript of the audio track.

**string enum**

Possible values:

- `static`: Fixed-rate frame extraction. All frames placed in context.
- `agentic`: Model-driven dynamic navigation.
- `auto`: The server picks STATIC or AGENTIC for each video based on its duration. Short videos are processed statically and long videos agentically.

**name**: `string`

A user-defined name for this content block. Can be referenced by the model in the final response.

**mime_type**: `string enum`

The mime type of the video.

Possible values:

- `video/mp4`: MP4 video format
- `video/mpeg`: MPEG video format
- `video/mpg`: MPG video format
- `video/mov`: MOV video format
- `video/avi`: AVI video format
- `video/x-flv`: FLV video format
- `video/webm`: WebM video format
- `video/wmv`: WMV video format
- `video/3gpp`: 3GPP video format

**Example**

**Video**

```json
{
  "type": "video",
  "uri": "https://www.youtube.com/watch?v=9hE5-98ZeCg"
}
```

### Tool {#Resource:Tool .hide-from-toc}

A tool that can be used by the model.

**Polymorphic Types:**

**CodeExecution**

A tool that can be used by the model to execute code.

**type**: required `object`

Value: `code_execution`

**Example**

REST

```sh
curl -X POST https://generativelanguage.googleapis.com/v1beta/interactions \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-4-hydrogen",
    "tools": [{
      "type": "code_execution"
    }],
    "input": "Calculate the first 10 Fibonacci numbers"
  }'
```

Python

```python
from google import genai

client = genai.Client()
response = client.interactions.create(
    model="gemini-4-hydrogen",
    tools=[{"type": "code_execution"}],
    input="Calculate the first 10 Fibonacci numbers",
)
print(response.output_text)
```

JavaScript

```javascript
import {GoogleGenAI} from '@google/genai';

const ai = new GoogleGenAI({});
const interaction = await ai.interactions.create({
  model: 'gemini-4-hydrogen',
  tools: [{type: 'code_execution'}],
  input: 'Calculate the first 10 Fibonacci numbers',
});
console.log(interaction.output_text);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CodeExecution;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import com.google.genai.gaos.models.operations.CreateInteractionResponse;
import java.util.List;

Client client = new Client();
CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model("gemini-4-hydrogen")
        .tools(List.of(new CodeExecution()))
        .input(InteractionsInput.of("Calculate the first 10 Fibonacci numbers"))
        .build();
CreateInteractionResponse response =
    client.interactions.create(CreateInteractionRequestBody.of(params));
Interaction interaction =
    response.interaction().orElseThrow(() -> new RuntimeException("No interaction returned"));
System.out.println(interaction.outputText().orElse(""));
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"
    "google.golang.org/genai"
    gaos_interactions "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    tool := gaos_interactions.NewTool(gaos_interactions.CodeExecution{})

    body := operations.NewCreateInteractionRequestBody(gaos_interactions.CreateModelInteraction{
        Model: gaos_interactions.Model("gemini-4-hydrogen"),
        Input: genai.Ptr(gaos_interactions.NewInteractionsInput("Calculate the first 10 Fibonacci numbers")),
        Tools: []gaos_interactions.Tool{tool},
    })

    req := operations.CreateInteractionRequest{
        Body: body,
    }

    res, err := client.Interactions.Create(ctx, req)
    if err != nil {
        log.Fatal(err)
    }

    if res.Interaction != nil && res.Interaction.OutputText != nil {
        fmt.Println(*res.Interaction.OutputText)
    }
}
```

C#

```csharp
using System;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();
var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Tools = [new CodeExecution()],
    Input = "Calculate the first 10 Fibonacci numbers",
});
Console.WriteLine(response.Interaction?.OutputText);
```

**ComputerUse**

A tool that can be used by the model to interact with the computer.

**type**: required `object`

Value: `computer_use`

**environment**: `string enum`

The environment being operated.

Possible values:

- `browser`: Operates in a web browser.
- `mobile`: Operates in a mobile environment.
- `desktop`: Operates in a desktop environment.

**excluded_predefined_functions**: `string array`

The list of predefined functions that are excluded from the model call.

**enable_prompt_injection_detection**: `boolean`

Whether enable the prompt injection detection check on computer-use request.

**disabled_safety_policies**: `string enum array`

Optional. Disabled safety policies for computer use.

Possible values:

- `financial_transactions`: Safety policy for financial transactions.
- `sensitive_data_modification`: Safety policy for sensitive data modification.
- `communication_tool`: Safety policy for communication tools (e.g. Gmail, Chat, Meet).
- `account_creation`: Safety policy for account creation.
- `data_modification`: Safety policy for data modification.
- `user_consent_management`: Safety policy for user consent management.
- `legal_terms_and_agreements`: Safety policy for legal terms and agreements.

**Example**

REST

```sh
curl -X POST https://generativelanguage.googleapis.com/v1beta/interactions \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-4-hydrogen",
    "tools": [{
      "type": "computer_use"
    }],
    "input": "Find a flight to Tokyo"
  }'
```

Python

```python
from google import genai

client = genai.Client()
response = client.interactions.create(
    model="gemini-4-hydrogen",
    tools=[{"type": "computer_use"}],
    input="Find a flight to Tokyo",
)
print(response.output_text)
```

JavaScript

```javascript
import {GoogleGenAI} from '@google/genai';

const ai = new GoogleGenAI({});
const interaction = await ai.interactions.create({
  model: 'gemini-4-hydrogen',
  tools: [{type: 'computer_use'}],
  input: 'Find a flight to Tokyo',
});
console.log(interaction.output_text);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.ComputerUse;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import com.google.genai.gaos.models.operations.CreateInteractionResponse;
import java.util.List;

Client client = new Client();
CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model("gemini-4-hydrogen")
        .tools(List.of(new ComputerUse()))
        .input(InteractionsInput.of("Find a flight to Tokyo"))
        .build();
CreateInteractionResponse response =
    client.interactions.create(CreateInteractionRequestBody.of(params));
Interaction interaction =
    response.interaction().orElseThrow(() -> new RuntimeException("No interaction returned"));
System.out.println(interaction.outputText().orElse(""));
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"
    "google.golang.org/genai"
    gaos_interactions "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    tool := gaos_interactions.NewTool(gaos_interactions.ComputerUse{})

    body := operations.NewCreateInteractionRequestBody(gaos_interactions.CreateModelInteraction{
        Model: gaos_interactions.Model("gemini-4-hydrogen"),
        Input: genai.Ptr(gaos_interactions.NewInteractionsInput("Find a flight to Tokyo")),
        Tools: []gaos_interactions.Tool{tool},
    })

    req := operations.CreateInteractionRequest{
        Body: body,
    }

    res, err := client.Interactions.Create(ctx, req)
    if err != nil {
        log.Fatal(err)
    }

    if res.Interaction != nil && res.Interaction.OutputText != nil {
        fmt.Println(*res.Interaction.OutputText)
    }
}
```

C#

```csharp
using System;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();
var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Tools = [new ComputerUse()],
    Input = "Find a flight to Tokyo",
});
Console.WriteLine(response.Interaction?.OutputText);
```

**FileSearch**

A tool that can be used by the model to search files.

**type**: required `object`

Value: `file_search`

**file_search_store_names**: `string array`

The file search store names to search.

**top_k**: `integer`

The number of semantic retrieval chunks to retrieve.

**metadata_filter**: `string`

Metadata filter to apply to the semantic retrieval documents and chunks.

**Example**

REST

```sh
curl -X POST https://generativelanguage.googleapis.com/v1beta/interactions \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-4-hydrogen",
    "tools": [{
      "type": "file_search",
      "file_search_store_names": ["fileSearchStores/m64d1sevsr4y-xfyawui3fxqg"]
    }],
    "input": "Who is the author of the book?"
  }'
```

Python

```python
from google import genai

client = genai.Client()

# Create a file search store so we have a valid one to use.
store = client.file_search_stores.create()

response = client.interactions.create(
    model="gemini-4-hydrogen",
    tools=[
        {"type": "file_search", "file_search_store_names": [store.name]}
    ],
    input="What documents are available?",
)
print(response.output_text)
```

JavaScript

```javascript
import {GoogleGenAI} from '@google/genai';

const ai = new GoogleGenAI({});

// Create a file search store so we have a valid one to use.
const store = await ai.fileSearchStores.create({});
if (!store.name) {
  throw new Error('Store creation failed: Name is undefined');
}

const interaction = await ai.interactions.create({
  model: 'gemini-4-hydrogen',
  tools: [
    {
      type: 'file_search',
      file_search_store_names: [store.name],
    },
  ],
  input: 'What documents are available?',
});
console.log(interaction.output_text);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.FileSearch;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import com.google.genai.gaos.models.operations.CreateInteractionResponse;
import com.google.genai.types.CreateFileSearchStoreConfig;
import com.google.genai.types.FileSearchStore;
import java.util.List;

Client client = new Client();

// Create a file search store so we have a valid one to use.
FileSearchStore store =
    client.fileSearchStores.create(CreateFileSearchStoreConfig.builder().build());
String storeName = store.name().orElseThrow();

FileSearch tool = FileSearch.builder().fileSearchStoreNames(List.of(storeName)).build();
CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model("gemini-4-hydrogen")
        .tools(List.of(tool))
        .input(InteractionsInput.of("What documents are available?"))
        .build();
CreateInteractionResponse response =
    client.interactions.create(CreateInteractionRequestBody.of(params));
Interaction interaction =
    response.interaction().orElseThrow(() -> new RuntimeException("No interaction returned"));
System.out.println(interaction.outputText().orElse(""));
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"
    "google.golang.org/genai"
    gaos_interactions "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }


    tool := gaos_interactions.NewTool(gaos_interactions.FileSearch{
        FileSearchStoreNames: []string{store.Name},
    })

    body := operations.NewCreateInteractionRequestBody(gaos_interactions.CreateModelInteraction{
        Model: gaos_interactions.Model("gemini-4-hydrogen"),
        Input: genai.Ptr(gaos_interactions.NewInteractionsInput("What documents are available?")),
        Tools: []gaos_interactions.Tool{tool},
    })

    req := operations.CreateInteractionRequest{
        Body: body,
    }

    res, err := client.Interactions.Create(ctx, req)
    if err != nil {
        log.Fatal(err)
    }

    if res.Interaction != nil && res.Interaction.OutputText != nil {
        fmt.Println(*res.Interaction.OutputText)
    }
}
```

C#

```csharp
using System;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();
var storeName = "fileSearchStores/my-file-search-store";


var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-4-hydrogen",
    Tools = [new FileSearch { FileSearchStoreNames = [storeName] }],
    Input = "What documents are available?",
});
Console.WriteLine(response.Interaction?.OutputText);
```

**[Function](/api-reference/interactions-api/create-interaction#Resource:Function)**

A tool that can be used by the model.

**type**: required `object`

Value: `function`

**name**: `string`

The name of the function.

**description**: `string`

A description of the function.

**parameters**: `object`

The JSON Schema for the function's parameters. Supports a subset of JSON Schema. `minLength`, `maxLength`, `minProperties`, `maxProperties`, `uniqueItems`, `contains`, `minContains`, and `maxContains` are ignored and not enforced.

**defer_loading**: `boolean`

If true, the function's loading is deferred.

**short_description**: `string`

A brief description of the function, shown to the model as a short summary of functions with `defer_loading` set to true.

**Example**

REST

```sh
curl -X POST https://generativelanguage.googleapis.com/v1beta/interactions \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemin

[The verbatim page text stops here, 179820 of 296983 characters in; re-fetching this URL at the same offset returns the same split. What follows is a model-extracted summary, for your request, of the remaining 117163 characters (its final 17163 characters were not read at all).]
**Step resource definitions**

**FunctionCallStep** (`type` value: `function_call`)
- **name**: required `string`. "The name of the tool to call."
- **arguments**: required `object`. "The arguments to pass to the function."
- **id**: required `string`. "A unique ID for this specific tool call."
- **type**: required `object`.

**FunctionResultStep** (`type` value: `function_result`)
- **result**: required `array`, `object`, or `string`. "The result of the tool call."
- **call_id**: required `string`. "ID to match the ID from the function call block."
- **type**: required `object`.
- **name**: `string`. "The name of the tool that was called."
- **is_error**: `boolean`. "Whether the tool call resulted in an error."

**ThoughtStep** (`type` value: `thought`)
- **type**: required `object`.
- **signature**: `string`. "A signature hash for backend validation."
- **summary**: `Content array`. "A summary of the thought."

**ModelOutputStep** (`type` value: `model_output`)
- **type**: required `object`.
- **content**: `Content array`. No field description given.

**UserInputStep** (`type` value: `user_input`)
- **type**: required `object`.
- **content**: `Content array`. No field description given.

**Error response shape**

The ErrorEvent has these fields:
- **event_type**: required `object`, value `error`.
- **error**: `Error`, containing **code** (`string`): "A URI that identifies the error type." and **message** (`string`): "A human-readable error message."
- **event_id**: `string`. "The event_id token to be used to resume the interaction stream, from this event."

Example:
```json
{
  "error": {
    "code": "not_found",
    "message": "Failed to get completed interaction: Result not found."
  },
  "event_type": "error"
}
```

**Store field, previous_interaction_id, and store=false**

Not stated. The provided content is truncated and contains no `store` field description, no `previous_interaction_id` description, and no statement about whether stored interactions are required or whether `store: false` results in no retention.
</fetched-web-content>
````

**Tool call: `SubagentHandback`**

```json
{
 "message": "Follow-up: Gemini Interactions API (beta). Sources: https://aistudio.google.com/api-reference/interactions-api/create-interaction (read to about 40k chars verbatim, rest partly via model summary), https://aistudio.google.com/api-reference/interactions-api (overview, Interaction resource, Step/Content types, read verbatim in part and via summary), https://aistudio.google.com/docs/function-calling (streaming section; the stateless round trip was not located), https://aistudio.google.com/docs/thinking (verbatim), https://aistudio.google.com/docs/structured-output (verbatim start, rest via summary). Items marked (summary) came from a model-extracted summary, not verbatim text.\n\n1. Endpoint and headers\n- POST https://generativelanguage.googleapis.com/v1beta/interactions. The reference marks this as the beta version; the stable one is available with ?api-version=v1.\n- Auth: \"x-goog-api-key: $GEMINI_API_KEY\" plus \"Content-Type: application/json\" (all REST examples).\n- Version header: \"Api-Revision: 2026-05-20\" appears in the REST examples on the thinking and structured-output pages. The create-interaction example does not use it, and no page says it is required. Treat it as optional and not stated as required.\n- Streaming: add ?alt=sse to the URL, and set \"stream\": true (function-calling REST example).\n- Other methods: POST /v1beta/interactions/{id}/cancel, GET /v1beta/interactions/{id}, DELETE /v1beta/interactions/{id}.\n\n2. Request body\n- model: \"gemini-4-hydrogen\". Also required unless agent is set.\n- input: string, a Content array, or a Step array. Verbatim forms:\n  \"input\": \"Hello, how are you?\"\n  \"input\": [{\"type\": \"user_input\", \"content\": [{\"type\": \"text\", \"text\": \"Hello!\"}]}, {\"type\": \"model_output\", \"content\": [{\"type\": \"text\", \"text\": \"Hi!\"}]}, {\"type\": \"user_input\", \"content\": [{\"type\": \"text\", \"text\": \"What is the capital of France?\"}]}]\n  A bare content list also works, e.g. [{\"type\": \"text\", \"text\": \"...\"}, {\"type\": \"image\", \"data\": \"BASE64\", \"mime_type\": \"image/png\"}].\n- system_instruction: a plain string, e.g. \"system_instruction\": \"Respond in French.\" (verbatim type \"string\"). Not a Content object.\n- tools: array of Function tools, verbatim:\n  {\"type\": \"function\", \"name\": \"get_weather\", \"description\": \"Get the current weather in a given location\", \"parameters\": {\"type\": \"object\", \"properties\": {\"location\": {\"type\": \"string\", \"description\": \"...\"}}, \"required\": [\"location\"]}}\n  Extra fields: defer_loading (boolean), short_description (string). parameters: \"Supports a subset of JSON Schema. minLength, maxLength, minProperties, maxProperties, uniqueItems, contains, minContains, and maxContains are ignored and not enforced.\" additionalProperties is not mentioned in the reference, so it is not confirmed.\n- tool_choice: either the string \"auto\" | \"any\" | \"none\" | \"validated\", or {\"allowed_tools\": {\"mode\": \"any\", \"tools\": [\"my_tool\"]}}. Conflict: the create-interaction field list puts tool_choice at top level. The streaming example puts \"tool_choice\": \"validated\" inside generation_config. Both appear in the docs.\n- generation_config (fields in the reference): seed (integer), stop_sequences (string array), tool_choice, stream_function_call_arguments (boolean; preview, Gemini 3 and later on v1beta), thinking_level (\"minimal\" | \"low\" | \"medium\" | \"high\" | \"xhigh\"), thinking_summaries (\"auto\" | \"none\"), max_output_tokens (integer), plus video, transcription and speech fields. Example: \"generation_config\": {\"thinking_level\": \"low\"}.\n  - Gemini 4 Hydrogen support (thinking page table): low, medium, high, xhigh; default high. minimal is not supported on Gemini 4.\n  - temperature: not stated in the Interactions generation_config list. The generateContent page says temperature is silently ignored on Gemini 3.6 Flash and newer, but that is a different API.\n- response_format (structured output): verbatim\n  \"response_format\": {\"type\": \"text\", \"mime_type\": \"application/json\", \"schema\": {\"type\": \"object\", \"properties\": {...}, \"required\": [...]}}\n  The docs note this is a preview feature for Gemini 4 and Gemini 3 series models. The output JSON is read from output_text in the SDK examples. The raw step field that holds it is not stated.\n- previous_interaction_id: string, \"The ID of the previous interaction, if any.\"\n- Other request fields: store (bool), background (bool), stream (bool), service_tier (\"flex\" | \"standard\" | \"priority\"), safety_settings, labels, environment, webhook_config, cache_control.\n\n3. Stateless multi-turn (you send the history yourself)\n- Send the full history in input as a Step array: previous user_input and model_output steps, plus your function_call and function_result steps, in order, then the new user_input step. Omit previous_interaction_id.\n- Thought steps: the thinking page says, for stateless mode, \"You **MUST** always resend all `thought` blocks exactly as they were received from the model.\" and \"You should **NOT** remove or modify thought blocks from the history, as they contain the signatures required for the model to continue its reasoning.\"\n- Function call step (FunctionCallStep, verbatim field list): {\"type\": \"function_call\", \"id\": \"...\", \"name\": \"get_weather\", \"arguments\": {...}}. Each field is marked required in the reference: name, arguments, id. signature (string, \"A signature hash for backend validation.\") also appears in the streaming example: {\"id\": \"WjGHtKV3\", \"signature\": \"...\", \"type\": \"function_call\", \"name\": \"write_file\", \"arguments\": {}}. arguments is an object in the reference and in the stream example. In the stream the arguments are sent as arguments_delta strings.\n- Function result step (FunctionResultStep): {\"type\": \"function_result\", \"call_id\": \"...\", \"name\": \"get_weather\", \"result\": ..., \"is_error\": false}. Required: result (array, object or string), call_id, type. Optional: name, is_error (boolean).\n- Thought step: {\"type\": \"thought\", \"signature\": \"...\", \"summary\": [{\"type\": \"text\", \"text\": \"...\"}]}. signature is \"A signature hash for backend validation.\" summary is optional.\n- Model output step: {\"type\": \"model_output\", \"content\": [{\"type\": \"text\", \"text\": \"...\"}]}.\n- Full stateless round-trip example: not located in the pages read. The function-calling page's stateless section was not reached.\n\n4. Storage and privacy\n- store: boolean, input only, \"Whether to store the response and request for later retrieval.\" Use \"store\": false to ask not to keep it. Default is not stated.\n- Retention period: not stated.\n- previous_interaction_id: the thinking page says \"when you use the Interactions API in stateful mode (by setting `store: true` and passing the `previous_interaction_id` in subsequent turns), the server automatically manages the conversation state.\" So stateful use is described with store: true. Whether previous_interaction_id strictly requires store is not explicitly stated.\n- Stateless (store false or omitted) is described as: \"If you are managing the conversation state yourself (stateless mode) and passing the full history of inputs and outputs in each request\".\n\n5. Response\n- Interaction fields (verbatim example): id, created, updated, model, object (\"interaction\"), status, steps, usage. Also errors (array of {code, message}), continuation_token (set when status is requires_continuation).\n- status values: in_progress, requires_action, completed, failed, cancelled, incomplete, requires_continuation. incomplete = \"completed, but contains incomplete results (e.g. hitting max_tokens)\".\n- steps: the reference shows these step types: user_input, model_output, thought, function_call, function_result, system_input, processing_call, processing_result, tool_search_call, tool_search_result, url_context_call, url_context_result, plus code execution, file search, Google Maps, Google Search and MCP call/result steps (names only in the summary).\n- usage (verbatim example): {\"input_tokens_by_modality\": [{\"modality\": \"text\", \"tokens\": 7}], \"total_cached_tokens\": 0, \"total_input_tokens\": 7, \"total_output_tokens\": 23, \"total_thought_tokens\": 49, \"total_tokens\": 79, \"total_tool_use_tokens\": 0}. Other usage fields: initial_input_tokens, cached_tokens_by_modality, output_tokens_by_modality, tool_use_tokens_by_modality, grounding_tool_count.\n\n6. Errors and blocked output\n- Interaction.errors: array of {\"code\": string (a URI identifying the error type), \"message\": string}. Present on the resource; when it appears for status failed is not stated.\n- Streamed error event (verbatim): {\"error\": {\"code\": \"not_found\", \"message\": \"Failed to get completed interaction: Result not found.\"}, \"event_type\": \"error\"} and an event_id field to resume the stream.\n- HTTP error body for a failed create request: not stated in the pages read.\n- Blocked or safety response: not stated. Safety settings are defined by harm category and threshold (block_low_and_above, block_medium_and_above, block_only_high, off), but no blocked-response shape is documented.\n\n7. Model existence check\n- Not stated. The Interactions endpoints are create, cancel, get and delete by interaction id. No model listing or model-get endpoint appears in the pages read.\n\nConflicts and gaps to check against a live call: tool_choice location (top level vs generation_config); Api-Revision requirement; the stateless function-call round trip; store default and retention; blocked-response shape; HTTP error body."
}
```

**Tool result:**

```
{"success":true,"message":"Report delivered to your caller."}
```
