# What is a personal access token?

A personal access token is a long, random password that you create for one specific job. It lets a program act on your account without you typing your real password.

Think of a hotel key card. The front desk can make you a card that opens only your room, only for your stay, and you can cancel it at any time. If you lose it, your whole life is not at risk. A personal access token works the same way: you create it in your account, choose exactly what it is allowed to do (this is called its scope), and delete it when you are done.

## Why the For Developers section asks for one

The tests for Contoso Clipper check that saving a clip really works. To do that, they talk to the Contoso Notes service (through its API, the door that programs use to reach the service). The service will only let them in if they can prove they act for a real account, and the token is that proof.

The README asks for a token with the `clips:write` scope, which means "allowed to save clips and nothing else." You create it in Contoso Notes under **Account** > **Developer settings** > **Tokens**, then hand it to the tests when you run them.

Two things to know:

- Treat the token like a password. Anyone who has it can save clips to your account, so the README says never to commit it (never put it in the project's saved code history, where others could see it).
- You only need one if you are testing the code. People who just install and use Contoso Clipper never need a token.
