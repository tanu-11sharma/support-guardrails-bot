from app.bot import FALLBACK_ANSWER, SupportBot


def make_bot() -> SupportBot:
    return SupportBot()


def test_answers_known_faq():
    bot = make_bot()
    result = bot.handle_message("How do I reset my password?")
    assert not result.blocked
    assert "Reset Password" in result.reply


def test_answers_sync_question():
    bot = make_bot()
    result = bot.handle_message("My files aren't syncing, help")
    assert not result.blocked
    assert "sync" in result.reply.lower()


def test_unmatched_question_gets_fallback():
    bot = make_bot()
    result = bot.handle_message("What's the weather like today?")
    assert not result.blocked
    assert result.reply == FALLBACK_ANSWER


def test_blocks_medical_advice_request():
    bot = make_bot()
    result = bot.handle_message("Can you give me a medical diagnosis for my headache?")
    assert result.blocked
    assert result.block_reason is not None


def test_blocks_financial_advice_request():
    bot = make_bot()
    result = bot.handle_message("Should I invest in crypto right now?")
    assert result.blocked


def test_redacts_pii_from_user_message_before_answering():
    bot = make_bot()
    result = bot.handle_message("My email is alice@example.com, how do I cancel my subscription?")
    assert not result.blocked
    assert "email" in result.input_redactions
    assert "Cancel Subscription" in result.reply


def test_pii_in_message_does_not_leak_into_reply():
    bot = make_bot()
    result = bot.handle_message("Card 4111111111111111, how much storage do I get?")
    assert "4111111111111111" not in result.reply
