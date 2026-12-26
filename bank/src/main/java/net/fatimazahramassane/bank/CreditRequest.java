package net.fatimazahramassane.bank;
import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;
import jakarta.validation.constraints.*;

enum CreditStatus { PENDING, ACCEPTED, REFUSED }
enum CreditChannel { ANGULAR, TELEGRAM }
record CreditRequest(UUID id,String reference,String customerId,BigDecimal amount,int durationMonths,
    CreditStatus status,CreditChannel channel,String reason,Instant createdAt,Instant decidedAt,String decidedBy){}
record Deposit(@NotNull @Positive @Digits(integer=13,fraction=2) BigDecimal amount,
               @Positive int durationMonths,@NotNull UUID requestId,@AssertTrue boolean confirmed){}
record Decision(@NotNull CreditStatus status,@NotBlank @Size(max=500) String reason){}
record Link(@Pattern(regexp="[0-9]{1,20}") @NotNull String telegram,@NotNull UUID code){}