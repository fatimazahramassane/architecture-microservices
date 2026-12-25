package net.fatimazahramassane.bank;
import org.springframework.boot.*;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.*;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationConverter;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.kafka.listener.DefaultErrorHandler;
import org.springframework.util.backoff.FixedBackOff;
import org.springframework.web.bind.annotation.*;
import org.springframework.dao.DataIntegrityViolationException;
import java.util.*;

@SpringBootApplication
@EnableScheduling
public class Bank {
    public static void main(String[] args){ SpringApplication.run(Bank.class,args); }

    @Bean DefaultErrorHandler retries(){
        return new DefaultErrorHandler(new FixedBackOff(3000,FixedBackOff.UNLIMITED_ATTEMPTS));
    }

    @Bean SecurityFilterChain security(HttpSecurity http) throws Exception {
        var converter=new JwtAuthenticationConverter();
        converter.setJwtGrantedAuthoritiesConverter(jwt -> {
            List<String> roles=jwt.getClaimAsStringList("roles");
            if(roles==null || jwt.getSubject()==null) return List.of();
            return roles.stream().map(SimpleGrantedAuthority::new)
                    .map(org.springframework.security.core.GrantedAuthority.class::cast).toList();
        });
        return http.csrf(c->c.disable())
            .sessionManagement(s->s.sessionCreationPolicy(org.springframework.security.config.http.SessionCreationPolicy.STATELESS))
            .authorizeHttpRequests(a->a
                .dispatcherTypeMatchers(jakarta.servlet.DispatcherType.ERROR).permitAll()
                .requestMatchers("/actuator/health").permitAll()
                .requestMatchers("/internal/**").hasAuthority("BOT")
                .requestMatchers("/api/advisor/**","/api/audit/**").hasAuthority("ADVISOR")
                .requestMatchers("/api/client/**").hasAuthority("CLIENT")
                .anyRequest().denyAll())
            .oauth2ResourceServer(o->o.jwt(j->j.jwtAuthenticationConverter(converter))).build();
    }
}

@RestControllerAdvice
class Errors {
    @ExceptionHandler(DataIntegrityViolationException.class)
    @ResponseStatus(org.springframework.http.HttpStatus.CONFLICT)
    Map<String,String> conflict(){return Map.of("message","Opération incompatible avec les données enregistrées.");}
}