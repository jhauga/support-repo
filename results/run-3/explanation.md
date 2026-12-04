# What is a personal access token?

A personal access token is a long, random password that you create for a program instead of for yourself. It lets that program use your account without ever knowing your real password.

Think of a hotel key card. The front desk makes you a card that opens only your room, and only until you check out. If you lose it, the desk cancels that card and you keep your own identity. A token works the same way: you can limit what it may do (its "scope"), and you can cancel it at any time without changing your password.

## Why the For Developers section asks for one

The tests for Contoso Clipper check that saving a clip really works. To do that, they contact the Contoso Notes service, and the service only talks to programs that can prove they belong to an account. The token is that proof.

The section asks for a token with the `clips:write` scope, which means "allowed to save clips, and nothing else." You create it in Contoso Notes under **Account** > **Developer settings** > **Tokens**, then pass it to the test command.

The README also says never to commit a token. "Commit" means saving it into the project's shared history, where others could see it. Anyone who has your token can act as you within its limits, so keep it private. Tests that do not contact the service run without one, using `npm run test:unit`.

This matters only to people who build or test Contoso Clipper. If you just install and use it, you never need a token.
