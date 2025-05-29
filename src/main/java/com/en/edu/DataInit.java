package com.en.edu;

import com.en.edu.entity.Role;
import com.en.edu.entity.User;
import com.en.edu.repository.RoleRepository;
import com.en.edu.repository.UserRepository;
import com.en.edu.utils.UserEnum;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

import java.time.LocalDateTime;

@Configuration
public class DataInit {

    @Bean
    public CommandLineRunner initData (RoleRepository roleRepository, UserRepository userRepository, BCryptPasswordEncoder passwordEncoder){
        return args -> {
            // Tạo roles nếu chưa có
            if (roleRepository.count() == 0) {
                Role adminRole = new Role();
                adminRole.setName("ADMIN");
                roleRepository.save(adminRole);

                Role teacherRole = new Role();
                teacherRole.setName("TEACHER");
                roleRepository.save(teacherRole);

                Role parentsRole = new Role();
                parentsRole.setName("PARENTS");
                roleRepository.save(parentsRole);

                Role studentRole = new Role();
                studentRole.setName("STUDENT");
                roleRepository.save(studentRole);

                Role supportRole = new Role();
                supportRole.setName("SUPPORT");
                roleRepository.save(supportRole);
            }

            // Tạo user admin nếu chưa có
            if (userRepository.count() == 0) {
                Role adminRole = roleRepository.findByName("ADMIN").orElseThrow();

                User admin = new User();
                admin.setEmail("vuhoan485@gmail.com");
                admin.setPassword(passwordEncoder.encode("hoan10a8"));
                admin.setRole(adminRole);
                admin.setStatus(UserEnum.Status.ACTIVE);
                admin.setCreatedAt(LocalDateTime.now());
                userRepository.save(admin);
            }
        };
    }
}
