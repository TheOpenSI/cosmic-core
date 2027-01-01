# Welcome to Contribute to the OpenSI-CoSMIC Project

## Basic Steps for Contributing to Our Project

We suggest users follow [the standard guidelines](https://git-scm.com/book/en/v2/GitHub-Contributing-to-a-Project), with each step explained, to contribute to our project.
These include

- Fork our project.
- Create a topic branch from [dev](https://github.com/TheOpenSI/cosmic-core/tree/dev).
- Make some commits, either fixing a bug or adding a new service or endpoint, to improve the project, following [the Git conventions](docs/conventions/GIT.md).
- Push this topic branch to your fork.
- Open a Pull Request against `dev` on GitHub.
- Discuss, and optionally continue committing.
- We will merge or close the Pull Request.
- Sync our updated [dev](https://github.com/TheOpenSI/cosmic-core/tree/dev) back to your fork.

## Raise an Issue

If any issue is found in our project code, please create an issue ticket on GitHub with detailed description.
We will respond in time and close the ticket once it is solved.

## Propose a new service

Our project resource code is mainly distributed in [apis](apis), [src](src), [prompts](prompts), and [utils](utils).

- **API layer** ([apis](apis)) contains the FastAPI application, its routers and the shared request/response schemas.
- **Source code** ([src](src)) contains the system entry, LLM providers and tokenisers under [src/models](src/models) and [src/tokenise](src/tokenise), retrieval under [src/rag](src/rag), and the implementation of each service under [src/services](src/services).
- **Prompts** ([prompts](prompts)) contains the system and user prompts, grouped by model family, service and query analyser.
- **Tools** ([utils](utils)) contains shared tool/utility files and individual such files for each service.

To propose a new service for our project, please raise it in our Slack channel so maintainers can discuss the proposed service before opening a pull request.

## Propose a new API or new endpoint

To propose a new API or new endpoint, please raise it in our Slack channel, describing the endpoint, its inputs and outputs, and the affected service before opening a pull request.

## Contact
For technical or project support, refer to the Contact section in [README.md](README.md), which points to the repository's [CODEOWNERS](CODEOWNERS) file.