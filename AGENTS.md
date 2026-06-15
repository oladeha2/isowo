This project is a Fast API Application, the aim of the service is to provide a RESTful API that fullfills a bried for a take home assignment with these requirements:

Build a small service that integrates with an external API and surfaces interesting insights from
it.
You choose the integration — GitHub, Jira, Linear, Trello, GitLab, Bitbucket, Asana, Notion,
or anything else with a public API and meaningful collaboration data. Pick whatever you can get
running quickly and whatever lets you produce the most interesting result.
At minimum, your solution must:
1. Integrate with at least one external API and fetch enough data to compute something
meaningful. The more signals you pull in, the richer your output can be.
2. Expose at least one HTTP endpoint that returns an interesting insight over a given
period. For example:
○ Top contributors by number of commits on the main branch, PRs merged, or
lines changed.
○ Top reviewers by reviews submitted, review comments, or approvals.
○ Top closers by number of issues / tickets / tasks closed.
○ Anything else you find genuinely interesting — surprise us.
1. Expose a second endpoint that uses an LLM to synthesize a short narrative over
the numbers — a few sentences explaining what's interesting or unusual about the
data, with a root-cause hypothesis where the signal supports one, a confidence score,
and an evidence chain pointing back to the underlying numbers.


My solution to this for this application will be a Fantasy Premier League based application where the main metrics we are going to be looking at are specifically: 

Player Transfer History and the Success of Those Transfers.
We are essentially trying to answer the question: 

Who are the most active managers in terms of transfers and how successful are their transfers? We can measure transfer success by counting the total number of points gained from the players transferred in the game week after the transfer.

Our main external API will be the Fantasy Premier League API, which can be found at https://fantasy.premierleague.com/api/.

Scalability, readability and maintainbality of the code are key factors in the design of the application.
Do not be too verbose in the code, keep it concise and to the point.
Always run the lint commands in the Makefile to ensure the code is clean and follows the best practices.