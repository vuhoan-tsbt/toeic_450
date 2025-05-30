package com.en.edu.controller;

import com.en.edu.model.APIResponse;
import com.en.edu.model.request.UpdateProfileAdminRequest;
import com.en.edu.service.ProfileService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("api/v1/profile")
@RequiredArgsConstructor
public class ProfileController {

    private final ProfileService profileService;
    private final String GET_PROFILE = "/get";

    private final String EDIT_INFO = "/edit";

    @GetMapping (GET_PROFILE)
    public APIResponse<?> getUser() {
        return APIResponse.okStatus(profileService.getAdmin());
    }

    @PostMapping(EDIT_INFO)
    public APIResponse<?>  updateInfoAdmin(@RequestBody UpdateProfileAdminRequest profileAdminRequest){
        return APIResponse.okStatus(profileService.updateInfo(profileAdminRequest));
    }
}
