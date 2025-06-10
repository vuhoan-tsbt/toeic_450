package com.en.edu.service;

import com.cloudinary.Cloudinary;
import com.en.edu.repository.UserRepository;
import com.en.edu.security.UserPrincipal;

import com.en.edu.utils.Constants;
import com.en.edu.utils.StringRanDom;
import com.en.edu.utils.constants.PageableConstants;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.File;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;


@Service
@Slf4j

public class BaseService {

    @Value("${cloudinary.cloud-name}")
    protected String cloudName;

    @Value("${cloudinary.base_url}")
    protected String cloudUrl;

    @Autowired
    private  UserRepository userRepository;

    @Autowired
    private Cloudinary cloudinary;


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

    public Integer getCurrentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null) {
            return null;
        }
        Object principal = SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        Integer userId = null;
        if (principal instanceof UserDetails) {
            userId = ((UserPrincipal) principal).getUserId();
        } else if (!principal.equals("anonymousUser")) {
            userId = Integer.parseInt((String) principal);
        }
        return userId;
    }

    public PageRequest buildPageRequest(Integer page, Integer limit, Sort sort) {
        page = page == null ? PageableConstants.DEFAULT_PAGE : page - PageableConstants.DEFAULT_PAGE_INIT;
        limit = limit == null ? PageableConstants.DEFAULT_SIZE : limit;
        return PageRequest.of(page, limit, sort);
    }

    public PageRequest buildPageRequest(Integer page, Integer limit) {
        page = page == null ? PageableConstants.DEFAULT_PAGE : page - PageableConstants.DEFAULT_PAGE_INIT;
        limit = limit == null ? PageableConstants.DEFAULT_SIZE : limit;
        return PageRequest.of(page, limit);
    }

    public void uploadFile(MultipartFile file, String folder) throws IOException {
        File tempFile = File.createTempFile("temp", file.getOriginalFilename());
        file.transferTo(tempFile);
        Map<String, Object> params = new HashMap<>();
        params.put("folder", folder);

        Map uploadResult = cloudinary.uploader().upload(tempFile, params);
        uploadResult.get("secure_url").toString();
    }

    public  String getImageUrl(String folderFileName) {
        if (StringRanDom.isNullOrEmpty(folderFileName)) {
            return null;
        }
        String cleanCloudUrl = cloudUrl.replaceAll("/+$", "");           // Bỏ / cuối nếu có
        String cleanCloudName = cloudName.replaceAll("^/+", "");          // Bỏ / đầu nếu có
        String resourceType = Constants.RESOURCE_TYPE.replaceAll("^/+", "").replaceAll("/+$", "");
        String deliveryType = Constants.DELIVERY_TYPE.replaceAll("^/+", "").replaceAll("/+$", "");
        String cleanPath = folderFileName.replaceAll("^/+", "");

        return String.format("%s/%s/%s/%s/%s",
                cleanCloudUrl,
                cleanCloudName,
                resourceType,
                deliveryType,
                cleanPath
        );
    }
}
