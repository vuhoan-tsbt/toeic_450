package com.en.edu.service;

import com.en.edu.entity.User;
import com.en.edu.exception.AuthenticationException;
import com.en.edu.exception.MessageCode;
import com.en.edu.exception.NotFoundException;
import com.en.edu.exception.ServiceApiException;
import com.en.edu.model.request.LoginRequest;
import com.en.edu.repository.UserRepository;
import com.en.edu.security.AccessToken;
import com.en.edu.security.BaseUserDetailsService;
import com.en.edu.security.JwtProvider;
import com.en.edu.security.UserPrincipal;
import com.en.edu.utils.UserEnum;
import com.en.edu.utils.constants.APIConstants;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.util.Optional;


@Service
@RequiredArgsConstructor
public class AuthService extends BaseService {

    private final PasswordEncoder passwordEncoder;
    private final JwtProvider jwtProvider;
    private final BaseUserDetailsService userDetailService;
    private final UserRepository userRepository;

    public AccessToken signinAdmin(LoginRequest loginRequest) throws NotFoundException, AuthenticationException {
        User user = this.userRepository.findByEmail(loginRequest.getEmail()).orElseThrow(() ->
                new ServiceApiException(MessageCode.ERRORS_AUTH_NOT_FOUND.getCode(), MessageCode.ERRORS_AUTH_NOT_FOUND.getDisplay()));
        if (user.getStatus().equals(UserEnum.Status.PENDING) || user.getStatus().equals(UserEnum.Status.BLOCKED)) {
            throw new ServiceApiException(MessageCode.ERRORS_AUTH_USER_04.getCode(), MessageCode.ERRORS_AUTH_USER_04.getDisplay());
        } else if (user.getStatus().equals(UserEnum.Status.DELETED)) {
            throw new NotFoundException(NotFoundException.ERROR_USER_NOT_FOUND, APIConstants.NOT_FOUND_MESSAGE.replace(APIConstants.REPLACE_CHAR, APIConstants.USER));
        } else if (!this.passwordEncoder.matches(loginRequest.getPassword(), user.getPassword())) {
            throw new AuthenticationException(AuthenticationException.UNAUTHORIZED_INVALID_PASSWORD,
                    APIConstants.PASSWORD_INPUT_IS_INVALID, false);
        }
        Authentication authentication = new UsernamePasswordAuthenticationToken(new UserPrincipal().create(user, this.userDetailService.getAuthorities(user)), null, null);
        SecurityContextHolder.getContext().setAuthentication(authentication);
        return jwtProvider.createAccessToken(authentication, true, true);
    }

    public User getAdmin(Integer id) {
        Optional<User> user = userRepository.findById(id);
        return user.get();
    }
}
