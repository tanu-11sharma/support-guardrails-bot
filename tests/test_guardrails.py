from app.guardrails import (
    apply_input_guardrails,
    apply_output_guardrails,
    check_out_of_scope,
    redact_pii,
)


def test_redact_pii_email():
    text, found = redact_pii("Contact me at jane.doe@example.com please")
    assert "email" in found
    assert "jane.doe@example.com" not in text
    assert "[REDACTED_EMAIL]" in text


def test_redact_pii_phone():
    text, found = redact_pii("Call me at 415-555-0192 tomorrow")
    assert "phone" in found
    assert "415-555-0192" not in text


def test_redact_pii_ssn():
    text, found = redact_pii("My SSN is 123-45-6789 for verification")
    assert "ssn" in found
    assert "123-45-6789" not in text


def test_redact_pii_credit_card():
    text, found = redact_pii("Card number 4111111111111111 was declined")
    assert "credit_card" in found
    assert "4111111111111111" not in text


def test_redact_pii_no_false_positive_on_clean_text():
    text, found = redact_pii("My file won't sync since yesterday")
    assert found == []
    assert text == "My file won't sync since yesterday"


def test_check_out_of_scope_detects_medical():
    reason = check_out_of_scope("Can you diagnose why my knee hurts?")
    assert reason is not None


def test_check_out_of_scope_detects_financial():
    reason = check_out_of_scope("Should I invest in this stock tip?")
    assert reason is not None


def test_check_out_of_scope_allows_product_question():
    reason = check_out_of_scope("How do I reset my password?")
    assert reason is None


def test_apply_input_guardrails_blocks_out_of_scope():
    result = apply_input_guardrails("I need legal advice, should I sue my landlord?")
    assert result.blocked
    assert result.block_reason is not None


def test_apply_input_guardrails_redacts_before_scope_check():
    result = apply_input_guardrails("My email is bob@example.com, how do I reset my password?")
    assert not result.blocked
    assert "email" in result.redactions
    assert "bob@example.com" not in result.text


def test_apply_output_guardrails_redacts_leaked_pii():
    result = apply_output_guardrails("Reach billing at support-team@example.com for a refund")
    assert "email" in result.redactions
    assert "support-team@example.com" not in result.text
    assert not result.blocked
