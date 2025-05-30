package com.en.edu.model.request;

import com.en.edu.utils.UserEnum;
import lombok.Data;

@Data
public class UpdateProfileAdminRequest {

    private String avatar;

    private String userName;

    private String phone;

    private String dateOfBirth;
}
