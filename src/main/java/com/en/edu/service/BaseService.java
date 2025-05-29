package com.en.edu.service;

import com.en.edu.entity.User;
import com.en.edu.repository.UserRepository;
import com.en.edu.utils.RoleEnum;

import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.Optional;

@Service
@Slf4j

public class BaseService {

    @Autowired
    private  UserRepository userRepository;


//    public Optional<User> getUserByEmail(String email) {
//        Optional<User> user = this.userRepository.findFirstByEmail(email);
//        if (user.isPresent()) {
//            if (user.get().getRole().getName().equals(RoleEnum.Role.ADMIN.getCode())) {
//                return user;
//            } else if (user.get().getRole().getName().equals(RoleEnum.Role.SUPPORT.getCode())) {
//                return user;
//            } else if (user.get().getRole().getName().equals(RoleEnum.Role.TEACHER.getCode())) {
//                return user;
//            }
//        }
//        return Optional.empty();
//    }
}
