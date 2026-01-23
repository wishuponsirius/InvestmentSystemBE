package com.example.microservice.user_service.controller;

import com.example.microservice.user_service.dto.ApiResponse;
import com.example.microservice.user_service.entity.User;
import com.example.microservice.user_service.service.impl.AuthServiceImpl;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.security.SecurityRequirement;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/users")
@RequiredArgsConstructor
@Slf4j
@Tag(name = "User Management", description = "User management APIs (requires authentication)")
@SecurityRequirement(name = "bearerAuth")
public class UserController {

    private final AuthServiceImpl authService;

    @GetMapping("/me")
    @Operation(summary = "Get Current User", description = "Get currently authenticated user information")
    public ResponseEntity<ApiResponse> getCurrentUser() {
        try {
            Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
            String email = authentication.getName();
            
            User user = authService.getUserByEmail(email);
            
            return ResponseEntity.ok(
                    ApiResponse.builder()
                            .success(true)
                            .message("User information retrieved successfully")
                            .data(user)
                            .build()
            );
        } catch (Exception e) {
            log.error("Failed to get current user: {}", e.getMessage());
            return ResponseEntity
                    .badRequest()
                    .body(ApiResponse.builder()
                            .success(false)
                            .message(e.getMessage())
                            .build()
                    );
        }
    }

    @GetMapping("/profile")
    @Operation(summary = "Get User Profile", description = "Get user profile information")
    public ResponseEntity<ApiResponse> getUserProfile() {
        try {
            Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
            String email = authentication.getName();
            
            User user = authService.getUserByEmail(email);
            
            return ResponseEntity.ok(
                    ApiResponse.builder()
                            .success(true)
                            .message("Profile retrieved successfully")
                            .data(user)
                            .build()
            );
        } catch (Exception e) {
            log.error("Failed to get profile: {}", e.getMessage());
            return ResponseEntity
                    .badRequest()
                    .body(ApiResponse.builder()
                            .success(false)
                            .message(e.getMessage())
                            .build()
                    );
        }
    }

    @GetMapping("/validate-token")
    @Operation(summary = "Validate Token", description = "Validate JWT token")
    public ResponseEntity<ApiResponse> validateToken() {
        return ResponseEntity.ok(
                ApiResponse.builder()
                        .success(true)
                        .message("Token is valid")
                        .build()
        );
    }
}
