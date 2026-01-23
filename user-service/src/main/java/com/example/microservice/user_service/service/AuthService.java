package com.example.microservice.user_service.service;

import com.example.microservice.user_service.dto.LoginRequest;
import com.example.microservice.user_service.dto.LoginResponse;
import com.example.microservice.user_service.dto.RegisterRequest;
import com.example.microservice.user_service.dto.RegisterResponse;
import com.example.microservice.user_service.entity.User;

public interface AuthService {

    public LoginResponse login(LoginRequest request);

    public RegisterResponse register(RegisterRequest request);

    public void activateAccount(String token);
}
