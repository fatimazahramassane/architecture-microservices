package net.fatimazahramassane.bank;

import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.web.server.ResponseStatusException;
import static org.springframework.http.HttpStatus.*;

@Profile("credit")
@org.springframework.stereotype.Service
@org.springframework.transaction.annotation.Transactional
class CreditService {
    private final CreditRepository repository;

    CreditService(CreditRepository repository) {
        this.repository = repository;
    }

    public CreditRequest submit(String owner, Deposit deposit, CreditChannel channel) {
        if (owner == null || owner.isBlank()) throw new ResponseStatusException(FORBIDDEN);
        return repository.save(owner, deposit, channel);
    }

    public CreditRequest decide(String advisor, UUID id, Decision decision) {
        if (decision.status() == CreditStatus.PENDING) throw new ResponseStatusException(BAD_REQUEST);
        return repository.decide(advisor, id, decision);
    }
}
