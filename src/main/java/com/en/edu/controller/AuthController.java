package com.en.edu.controller;

import com.en.edu.model.APIResponse;
import com.en.edu.model.request.LoginRequest;
import com.en.edu.security.AccessToken;
import com.en.edu.service.AuthService;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.*;


@RestController
@RequestMapping("/api/v1/admin/auth")
public class AuthController {

    private final AuthService authService;

    private static final String SIGN_IN_ENDPOINT = "/signin";

    public AuthController(AuthService authService) {
        this.authService = authService;
    }

    @PostMapping(SIGN_IN_ENDPOINT)
    public APIResponse<AccessToken> authenticateUser(@Valid @RequestBody LoginRequest loginRequest) throws Exception {
        return APIResponse.okStatus(authService.signinAdmin(loginRequest));
    }
    @GetMapping ("/get/{id}")
    public APIResponse<?> getUser(@PathVariable Integer id) {
        return APIResponse.okStatus(authService.getAdmin(id));
    }
}
