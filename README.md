## Isowo Service

### Overview

The Isowo (pronounced eeshowo - Yoruba God of Trade) is a service that provides insights into the transfer activity and success of Fantasy Premier League managers.

The aim of this project is to integrate with a public-facing API that provides interesting collaboration data and use this data to compute meaningful insights. As well as this, the project will use an LLM to generate an insightful summary of the data, including a root-cause hypothesis where the signal supports one, a confidence score, and an evidence chain pointing back to the underlying numbers.

I took the approach for this project of treating Fantasy Premier League as a collaboration platform where players draft teams, make player transfers, accrue points and compete against each other. The insights and data I chose to look at specifically are how players perform in terms of their transfer activity and the success of those transfers. Transfers are one of the most important parts of Fantasy Premier League and understanding how many transfers players in a league are making, the average points ROI on players they transfer in, their hit rate and their best and worst transfers are all interesting metrics to look at and allow Fantasy Premier League players to analyse their performance and that of the people they are competing against.

### Repo Structure

```
isowo/
├── src/
│   ├── apps/
│   │   ├── api/                    # FastAPI application
│   │   │   ├── main.py             # App entrypoint, middleware, lifespan
│   │   │   └── v1/
│   │   │       ├── router.py       # v1 router aggregation
│   │   │       └── routes/
│   │   │           ├── managers.py  # /managers endpoint
│   │   │           ├── players.py   # /players endpoint
│   │   │           └── transfers.py # /transfers + analytics endpoints
│   │   └── celery/
│   │       └── main.py             # Celery app, beat schedule, task registration
│   ├── core/
│   │   ├── exceptions.py           # Custom exception classes
│   │   ├── logging.py              # Structured logging setup
│   │   ├── middleware.py            # Request/response middleware
│   │   ├── session.py              # MongoDB session management
│   │   ├── settings.py             # Pydantic settings from env vars
│   │   ├── utils.py                # Shared utilities
│   │   └── services/
│   │       ├── fpl.py              # FPL API client
│   │       └── openrouter.py       # OpenRouter LLM client
│   └── domains/
│       ├── managers/               # Manager domain (models, schemas, service, tasks)
│       ├── players/                # Player domain (models, schemas, service, tasks)
│       └── transfers/              # Transfer domain (models, schemas, service, tasks, prompts)
├── docker-compose.yml
├── Dockerfile
├── Makefile
├── pyproject.toml
└── .env.example
```

The codebase follows a domain-driven structure. Each domain (`managers`, `players`, `transfers`) contains its own models, schemas, service layer and Celery tasks, keeping concerns cleanly separated. Shared infrastructure like the FPL client, OpenRouter client, settings and middleware lives under `core/`.

### Running the application

To run the application you need Docker and Docker Compose installed.

**1. Set up environment variables**

Copy the example env file and add your OpenRouter API key:

```bash
cp .env.example .env
```

Then edit `.env` and set your key:

```
OPENROUTER_API_KEY=your-openrouter-api-key-here
```

This is the only variable you need to set. A default `LEAGUE_ID` is already configured in the application settings pointing to an existing FPL league, so no additional setup is required there.

**2. Start the application**

```bash
docker compose up -d
```

This brings up the API, the web UI, Celery worker, Celery beat scheduler, MongoDB, Redis, Mongo Express and Redis Commander.

You can view the API documentation at http://localhost:8009/docs to test out the endpoints and see the responses.

**3. Open the web UI**

A React UI ships as the `frontend` service and is served by nginx, which proxies API calls to the `api` service (so the browser stays same-origin and CORS is never an issue). Once the stack is up, open:

```
http://localhost:3030
```

From there you can pick 1–3 managers, choose a gameweek range, and compare their transfer activity side by side. The leading value in every stat is highlighted with a green border, and an AI scout report synthesises a narrative over the numbers with a confidence score and an evidence chain. The frontend source lives in `frontend/`.

### Architecture

The application is built using Python FastAPI and contains the following main components:

- The main Isowo API with the endpoints detailed below.

#### API Endpoints


| Endpoint                       | Method | Description                                                              | Query Parameters                                                                                                                                                                                                                                                                           |
| ------------------------------ | ------ | ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `/players`                     | GET    | Returns all synced FPL players.                                          | None                                                                                                                                                                                                                                                                                       |
| `/managers`                    | GET    | Returns all synced league managers.                                      | None                                                                                                                                                                                                                                                                                       |
| `/transfers`                   | GET    | Returns transfers with optional filtering by manager and gameweek range. | `entry_id` (int, optional) - filter by manager entry ID. `game_week_start` (int 1–38, optional) - start gameweek. `game_week_end` (int 1–38, optional) - end gameweek. `limit` (int 1–200, default 50) - max results to return. `offset` (int ≥ 0, default 0) - number of results to skip. |
| `/transfers/analytics`         | GET    | Returns transfer analytics for up to 3 managers over a gameweek range.   | `entry_ids` (list[int], required, max 3) - manager entry IDs. `game_week_start` (int 1–38, required) - start gameweek. `game_week_end` (int 1–38, required) - end gameweek.                                                                                                                |
| `/transfers/analytics/summary` | GET    | Returns an LLM-generated narrative summary of transfer analytics.        | `entry_ids` (list[int], required, max 3) - manager entry IDs. `game_week_start` (int 1–38, required) - start gameweek. `game_week_end` (int 1–38, required) - end gameweek.                                                                                                                |


The other main components are:

- A Celery Beat Scheduler and Celery Worker to sync manager, player and transfer data from the FPL API.
- A MongoDB instance to store manager, player and transfer data.
- A Redis instance used as the broker for the Celery workers.
- Mongo Express to view the data in MongoDB. (Not required to run the application, but useful for debugging.)
- Redis Commander to view the data in Redis. (Not required to run the application, but useful for debugging.)

#### Architecture Details

The diagram below shows the architecture of the application:

Isowo Architecture

Breaking down the system in more detail:

To avoid having to query the FPL API on every call to the analytics endpoint, there are four Celery tasks responsible for syncing the data we need:

- sync-fpl-players — syncs all players from the FPL API
- sync-fpl-managers — syncs all managers from the FPL API
- sync-fpl-transfers — syncs all transfers from the FPL API
- sync-fpl-transfer-points — syncs the transfer points from the FPL API

These tasks are scheduled to run every 6 hours, daily at midnight and every 30 minutes respectively. The transfer points job is scheduled to run every Tuesday at 9am at the end of each gameweek to score the transfers for the previous gameweek. For each job we read the relevant data and run an upsert operation against the MongoDB instance. We use MongoDB's bulk update operation to upsert the data as efficiently as possible, if there are no changes, the operation is skipped.

This means that at request time each of our routes only has to read from MongoDB rather than querying the FPL API directly, reducing the number of external API calls and improving the overall performance of the application.

#### FPL API Integration

The application integrates with four endpoints from the [Fantasy Premier League public API](https://fantasy.premierleague.com/api/). Below is a summary of each endpoint, where it is used in the codebase, and a trimmed example of the response shape we parse.

**`GET /bootstrap-static/`**

Returns the full static dataset for the current season — all players, teams, gameweeks and game settings. We use the `elements` array to sync player data (`sync-fpl-players` task) and the `events` array to determine which gameweeks have finished when scoring transfers.

<details>
<summary>Example response (trimmed)</summary>

```json
{
  "events": [
    {
      "id": 1,
      "name": "Gameweek 1",
      "deadline_time": "2024-08-16T17:30:00Z",
      "finished": true,
      "data_checked": true
    }
  ],
  "elements": [
    {
      "id": 1,
      "first_name": "Erling",
      "second_name": "Haaland",
      "web_name": "Haaland",
      "team": 13,
      "element_type": 4,
      "now_cost": 145,
      "total_points": 247
    }
  ]
}
```

</details>

**`GET /leagues-classic/{league_id}/standings/?page_standings={page}`**

Returns paginated standings for a classic league, including each manager's entry ID, name and rank. We paginate through all pages to build the full list of managers in the `sync-fpl-managers` task.

<details>
<summary>Example response (trimmed)</summary>

```json
{
  "standings": {
    "has_next": false,
    "results": [
      {
        "id": 1,
        "entry": 12345,
        "entry_name": "My FPL Team",
        "player_name": "John Doe",
        "rank": 1,
        "total": 1850
      }
    ]
  }
}
```

</details>

**`GET /entry/{entry_id}/transfers/`**

Returns every transfer a manager has made across the season. We fetch these for all managers in the league during the `sync-fpl-transfers` task, using bounded concurrency to avoid overwhelming the API.

<details>
<summary>Example response (trimmed)</summary>

```json
[
  {
    "element_in": 1,
    "element_in_cost": 145,
    "element_out": 42,
    "element_out_cost": 55,
    "entry": 12345,
    "event": 5,
    "time": "2024-09-14T10:30:00Z"
  }
]
```

</details>

**`GET /event/{event_id}/live/`**

Returns live per-player points for a specific gameweek. We use this in the `sync-fpl-transfer-points` task to look up the points each transferred-in player scored in the gameweek following the transfer, which is how we measure transfer success.

<details>
<summary>Example response (trimmed)</summary>

```json
{
  "elements": [
    {
      "id": 1,
      "stats": {
        "total_points": 12,
        "minutes": 90,
        "goals_scored": 2,
        "assists": 0
      }
    }
  ]
}
```

</details>

#### Isowo API Response Examples

**`GET /transfers/analytics`**

Returns a list of `ManagerAnalytics` objects, each containing the manager's transfer history over the requested gameweek range along with computed metrics — total trades, average and total ROI, hit rate, and the best and worst individual transfers. This is the core analytics endpoint and its output is also fed directly to the LLM for the summary endpoint.

<details>
<summary>Example response (trimmed)</summary>

```json
[
  {
    "manager": {
      "id": 12345,
      "entry": 12345,
      "player_name": "John Doe",
      "entry_name": "My FPL Team"
    },
    "transfers": [
      {
        "id": "12345-1-5",
        "event": 5,
        "element_in": {
          "id": 1,
          "code": 223340,
          "first_name": "Erling",
          "second_name": "Haaland",
          "web_name": "Haaland"
        },
        "element_in_cost": 145,
        "element_out": {
          "id": 42,
          "code": 176297,
          "first_name": "Dominic",
          "second_name": "Solanke",
          "web_name": "Solanke"
        },
        "element_out_cost": 55,
        "element_in_points": 12,
        "element_out_points": 2,
        "time": "2024-09-14T10:30:00Z",
        "roi": 10
      }
    ],
    "best_transfer": { "..." : "same shape as above" },
    "worst_transfer": { "..." : "same shape as above" },
    "total_trades": 8,
    "avg_roi": 4.5,
    "total_roi": 36,
    "hit_rate": 0.75,
    "total_transfers": 8
  }
]
```

</details>

**`GET /transfers/analytics/summary`**

Returns an LLM-generated narrative summary of the analytics data. The analytics output above is provided directly to the LLM along with a prompt detailing the requirements for the response. The LLM returns structured JSON containing a narrative, a confidence score, and an evidence chain pointing back to the underlying numbers. This structure is designed to be easy to parse, lending itself well to being displayed in a frontend application.

The application uses OpenRouter for the LLM API call, meaning an OpenRouter API key must be set in the environment variables.

<details>
<summary>Example response</summary>

```json
{
  "narrative": "John Doe has been the most active manager with 8 transfers across gameweeks 1–10, maintaining a strong 75% hit rate and an average ROI of 4.5 points per transfer. His best move was bringing in Haaland in GW5, who returned 12 points — a net gain of 10 over the outgoing Solanke. This suggests a pattern of targeting premium strikers during favourable fixture runs.",
  "confidence_score": 0.82,
  "evidence": [
    {
      "claim": "John Doe targets premium forwards during fixture swings",
      "data_points": [
        "8 total transfers with 75% hit rate",
        "Average ROI of 4.5 points per transfer",
        "Best transfer: Haaland in GW5 returning 12 points (ROI +10)"
      ],
      "transfer_ids": ["12345-1-5", "12345-42-8"]
    }
  ],
  "managers_analysed": [
    {
      "id": 12345,
      "entry": 12345,
      "player_name": "John Doe",
      "entry_name": "My FPL Team"
    }
  ]
}
```

</details>

### Trade-offs and Decisions

I used MongoDB because I did not want to deal with schema migrations for a project I wanted to implement quickly. Mongo is lightweight, easy to build with, and fits the document-oriented shape of the FPL API responses well. The data lands naturally without needing to flatten it into relational tables.

I used Celery because as the brief suggested I wanted to model this as closely as possible to something I could ship to production. In that scenario a background worker with a beat scheduler is the most scalable way to keep your application's data store in sync with an external source of truth. It cleanly separates the sync concern from the request path, meaning the API never blocks on upstream calls and the data stays fresh on a schedule.

I capped the analytics endpoints to a maximum of 3 managers per request to keep response times reasonable and to bound the amount of data fed into the LLM for the summary endpoint. This is a pragmatic limit that still allows meaningful head-to-head comparisons without risking timeouts or token limits.

### What I Would Do Next

If I had another day I would focus on two things:

1. **League standings tracking**: I would expand the application to track league standings over time, recording each manager's position week on week so we can keep a working log of how each user is performing and how positions are changing. I would mix this data into the transfer analytics to make the insights even richer — for example, correlating a manager's transfer activity with their movement up or down the table.

2. **Testing and evaluation**: I would add integration and unit tests for all endpoints except the summary endpoint. The summary endpoint would require a different approach — an eval harness where I would set up mock analytics data, generate the summary, and use a smaller model like Haiku to do an LLM-as-judge evaluation. This would look something like getting the smaller LLM to compare the response generated by the summary endpoint against a natural language description of what the response should contain, scoring it on accuracy, completeness and coherence.

### How I Used AI

My process for this project was to initially brainstorm what my idea was going to be. I knew I wanted to do something a bit different, something more tailored to me and not generic like GitHub or Linear, so I decided on something football related. I used AI for some initial research to understand what APIs are available, what data they provide and what would be feasible for a few days of work. This is how I ended up deciding on the FPL API and the specific data I was going to surface.

For the building itself I tend to use a lot of small, short, focused conversation threads, each aimed at implementing a single well-contained feature. I define the feature and how I want to implement it down to as much detail as possible, then I use a custom `/grill-me` skill to interrogate the idea before generating the plan with the LLM, building from the plan, and reviewing the code. This allows me to have a detailed and deep understanding of the code I am generating with the help of AI.

<details>
<summary>The grill-me skill</summary>

```
Interview me relentlessly about every aspect of this plan until we reach a shared understanding.
Walk down each branch of the design tree, resolving dependencies between decisions one-by-one.
For each question, provide your recommended answer.

Ask the questions one at a time.

If a question can be answered by exploring the codebase, explore the codebase instead.
```

</details>

