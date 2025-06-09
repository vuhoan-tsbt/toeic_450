package com.en.edu.model.request;

import com.en.edu.utils.RoleEnum;
import lombok.Data;

@Data
public class LessonRequest {

    private String title;

    private RoleEnum.ContentType contentType;

    private String videoUrl;

    private String textContent;
    private Integer orderNumber;
}
