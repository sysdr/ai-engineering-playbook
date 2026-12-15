"""List prices in USD per million tokens, December 2026. Check the provider's page before relying on them."""

PRICES = {
    "anthropic/claude-haiku-5-5": (0.10, 0.50),
    "anthropic/claude-sonnet-5-5": (2.00, 10.00),
    "anthropic/claude-opus-5-5": (4.00, 20.00),
    "anthropic/claude-fable-5-2": (8.00, 40.00),
}
ALIASES = {"fast": "anthropic/claude-haiku-5-5", "smart": "anthropic/claude-sonnet-5-5"}


def cost(model: str, tokens_in: int, tokens_out: int) -> float:
    p_in, p_out = PRICES[ALIASES.get(model, model)]
    return (tokens_in * p_in + tokens_out * p_out) / 1e6
