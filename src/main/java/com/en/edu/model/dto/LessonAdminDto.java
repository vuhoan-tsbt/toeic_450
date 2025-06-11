package com.en.edu.model.dto;

import com.en.edu.utils.RoleEnum;
import lombok.Data;

@Data
public class LessonAdminDto {

    private Integer id;

    private String title;

    private RoleEnum.ContentType contentType;

    private String videoUrl;

    private String textContent;

    private Integer orderNumber;

    public LessonAdminDto(Integer id, String title, RoleEnum.ContentType contentType, String videoUrl, String textContent, Integer orderNumber) {
        this.id = id;
        this.title = title;
        this.contentType = contentType;
        this.videoUrl = videoUrl;
        this.textContent = textContent;
        this.orderNumber = orderNumber;
    }
}
