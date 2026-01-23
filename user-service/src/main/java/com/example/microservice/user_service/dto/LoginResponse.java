package com.example.microservice.user_service.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDate;
import java.util.UUID;

import org.springframework.cglib.core.Local;

@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class LoginResponse {

    private String token;
    private String type = "Bearer";
    private UUID id;
    private String email;
    private String orgName;
    private String role;
    private LocalDate createDate;
    private LocalDate updateDate;

    public LoginResponse(String token, UUID id, String email, String orgName, String role, LocalDate createDate, LocalDate updateDate) {
        this.token = token;
        this.id = id;
        this.email = email;
        this.orgName = orgName;
        this.role = role;
        this.createDate = createDate;
        this.updateDate = updateDate;
    }

}
