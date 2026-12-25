package net.fatimazahramassane.bank;

import jakarta.validation.Validation;
import org.junit.jupiter.api.Test;
import java.math.BigDecimal;
import java.util.UUID;
import static org.junit.jupiter.api.Assertions.*;

class RulesTest {
    @Test void validation(){
        try(var factory=Validation.buildDefaultValidatorFactory()){
            var v=factory.getValidator();
            assertEquals(4,v.validate(new Deposit(BigDecimal.ZERO,0,null,false)).size());
            assertTrue(v.validate(new Deposit(BigDecimal.TEN,12,UUID.randomUUID(),true)).isEmpty());
            assertFalse(v.validate(new Decision(CreditStatus.ACCEPTED," ")).isEmpty());
        }
    }
}