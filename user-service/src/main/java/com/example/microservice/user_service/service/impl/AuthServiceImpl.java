package com.example.microservice.user_service.service.impl;

import com.example.microservice.user_service.config.JwtUtil;
import com.example.microservice.user_service.dto.LoginRequest;
import com.example.microservice.user_service.dto.LoginResponse;
import com.example.microservice.user_service.dto.RegisterRequest;
import com.example.microservice.user_service.dto.RegisterResponse;
import com.example.microservice.user_service.entity.User;
import com.example.microservice.user_service.repository.UserRepository;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.UUID;

@Service
@RequiredArgsConstructor
@Slf4j
public class AuthServiceImpl {

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtil jwtUtil;
    private final EmailServiceImpl emailService;

    @Transactional
    public LoginResponse login(LoginRequest request) {
        
        User user = userRepository.findByContactEmail(request.getEmail())
                .orElseThrow(() -> new UsernameNotFoundException("User not found with email: " + request.getEmail()));

        if (!user.getIsActive()) {
            throw new BadCredentialsException("User account is not active. Please check your email to activate your account.");
        }

        if (!passwordEncoder.matches(request.getPassword(), user.getPassword())) {
            throw new BadCredentialsException("Invalid email or password");
        }

        String token = jwtUtil.generateToken(user.getContactEmail(), user.getId(), user.getRole());

        log.info("Login successful for user: {}", user.getContactEmail());

        return new LoginResponse(token, user.getId(), user.getContactEmail(), user.getOrgName(), user.getRole(), user.getCreateDate().toLocalDate(), user.getUpdateDate() != null ? user.getUpdateDate().toLocalDate() : null);
    }

    @Transactional
    public RegisterResponse register(RegisterRequest request) {
        log.info("Registration attempt for email: {}", request.getEmail());

        if (userRepository.existsByContactEmail(request.getEmail())) {
            throw new IllegalArgumentException("Email is already registered");
        }

        String activationToken = UUID.randomUUID().toString();
        LocalDateTime tokenExpiry = LocalDateTime.now().plusHours(24);

        User user = User.builder()
                .orgName(request.getOrgName())
                .contactEmail(request.getEmail())
                .password(passwordEncoder.encode(request.getPassword()))
                .isActive(false)
                .role("USER")
                .createDate(LocalDateTime.now())
                .activationToken(activationToken)
                .activationTokenExpiry(tokenExpiry)
                .build();

        user = userRepository.save(user);

        try {
            emailService.sendActivationEmail(user.getContactEmail(), user.getOrgName(), activationToken);
            log.info("Activation email sent to: {}", user.getContactEmail());
        } catch (Exception e) {
            log.error("Failed to send activation email", e);
        }

        log.info("User registered successfully: {}", user.getContactEmail());

        return new RegisterResponse(user.getId(), user.getContactEmail(), user.getOrgName(), user.getRole(), user.getCreateDate().toLocalDate());
    }

    @Transactional
    public void activateAccount(String token) {
        User user = userRepository.findByActivationToken(token)
                .orElseThrow(() -> new IllegalArgumentException("Invalid activation token"));

        if (user.getActivationTokenExpiry().isBefore(LocalDateTime.now())) {
            throw new IllegalArgumentException("Activation token has expired");
        }

        if (user.getIsActive()) {
            throw new IllegalArgumentException("Account is already activated");
        }

        user.setIsActive(true);
        user.setActivationToken(null);
        user.setActivationTokenExpiry(null);
        userRepository.save(user);

        log.info("Account activated successfully for: {}", user.getContactEmail());
    }

    @Transactional
    public void resendActivationEmail(String email) {
        User user = userRepository.findByContactEmail(email)
                .orElseThrow(() -> new UsernameNotFoundException("User not found with email: " + email));

        if (user.getIsActive()) {
            throw new IllegalArgumentException("Account is already activated");
        }

        String activationToken = UUID.randomUUID().toString();
        LocalDateTime tokenExpiry = LocalDateTime.now().plusHours(24);

        user.setActivationToken(activationToken);
        user.setActivationTokenExpiry(tokenExpiry);
        userRepository.save(user);

        emailService.sendActivationEmail(user.getContactEmail(), user.getOrgName(), activationToken);
        log.info("Activation email resent to: {}", user.getContactEmail());
    }

    public User getUserByEmail(String email) {
        return userRepository.findByContactEmail(email)
                .orElseThrow(() -> new UsernameNotFoundException("User not found with email: " + email));
    }

}
