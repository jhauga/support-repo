# What is a personal access token?

A personal access token is a long, random password that you create for a program instead of for yourself. It proves to a service that the program is allowed to act on your account.

Think of a hotel key card. The front desk can print a card that opens only your room, only for your stay, and can cancel it at any time without changing your own ID. A token works the same way: you create it in your account, you choose what it may do (its "scope"), and you can delete it later without changing your password.

Why the For Developers section asks for one: the tests for Contoso Clipper save real test clips to a Contoso Notes account through its API (the doorway that lets programs talk to the service). The service will not let a program in without proof, so the tests need a token with the `clips:write` scope, which means "allowed to save clips" and nothing more. You create it under **Account** > **Developer settings** > **Tokens**.

Treat the token like a password. Anyone who has it can do what it allows, so never commit it to the project, where others could see it. People who only install and use Contoso Clipper do not need one.
