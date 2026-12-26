package net.fatimazahramassane.bank;

import jakarta.validation.Validation;
import jakarta.validation.Validator;
import jakarta.validation.ValidatorFactory;
import java.math.BigDecimal;
import java.util.UUID;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertTrue;

class DepositValidationTest {
    private static final ValidatorFactory FACTORY = Validation.buildDefaultValidatorFactory();
    private static final Validator VALIDATOR = FACTORY.getValidator();
    private static final UUID ID = UUID.randomUUID();

    @AfterAll
    static void closeFactory() {
        FACTORY.close();
    }

    @Test
    void acceptsConfirmedRequestWithTwoDecimalPlaces() {
        assertTrue(VALIDATOR.validate(new Deposit(new BigDecimal("1500.25"), 12, ID, true)).isEmpty());
    }

    @Test
    void rejectsInvalidAmounts() {
        for (String value : new String[]{"0", "-1", "1.001", "10000000000000"}) {
            rejects(new Deposit(new BigDecimal(value), 12, ID, true), "amount");
        }
        rejects(new Deposit(null, 12, ID, true), "amount");
    }

    @Test
    void requiresConfirmationDurationAndRequestId() {
        rejects(new Deposit(BigDecimal.ONE, 12, ID, false), "confirmed");
        rejects(new Deposit(BigDecimal.ONE, 0, ID, true), "durationMonths");
        rejects(new Deposit(BigDecimal.ONE, -12, ID, true), "durationMonths");
        rejects(new Deposit(BigDecimal.ONE, 12, null, true), "requestId");
    }

    private static void rejects(Deposit deposit, String field) {
        assertTrue(VALIDATOR.validate(deposit).stream()
                .anyMatch(error -> field.equals(error.getPropertyPath().toString())), field);
    }
}
