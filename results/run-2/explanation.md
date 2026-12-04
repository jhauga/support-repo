# What is a personal access token?

A personal access token is a long, random password that you create for a program instead of for yourself. It lets the program use your account without knowing your real password.

## How it works

Think of a hotel key card. The front desk can make you a card that opens only your room, and only for a while. If you lose it, they cancel that card, and your own ID is not affected.

A token works the same way. When you create one, you choose what it is allowed to do. This is called its scope. You can cancel it at any time without changing your account password.

## Why the For Developers section asks for one

The tests in Contoso Clipper check that saving a page really works. To do that, they talk to the Contoso Notes service (its API, which is the way programs talk to it). The service needs to know the request comes from you, so the tests present your token.

The section asks for a token with the `clips:write` scope. That means the token can save clips and nothing else. You create it in Contoso Notes under **Account** > **Developer settings** > **Tokens**.

## One rule to remember

Treat a token like a password. Anyone who has it can do what it allows, as you. That is why the README says never to commit it, meaning never save it into the project's shared files, where others could see it.

You only need a token if you are a developer running the tests that call the service. If you only install and use Contoso Clipper, you do not need one.
