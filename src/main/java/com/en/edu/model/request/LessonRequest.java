package com.en.edu.model.request;

import com.en.edu.utils.RoleEnum;
import lombok.Data;
import org.springframework.web.multipart.MultipartFile;

@Data
public class LessonRequest {

    private String title;

    private RoleEnum.ContentType contentType;

    private String file;

    private String textContent;
    private Integer orderNumber;
}
