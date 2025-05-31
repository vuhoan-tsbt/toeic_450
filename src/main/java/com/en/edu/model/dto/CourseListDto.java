package com.en.edu.model.dto;

import com.en.edu.utils.UserEnum;
import lombok.Data;

@Data
public class CourseListDto {

    private Integer id;

    private String title;

    private String description;

    private Float price;

    private UserEnum.StatusCourse status;

    public CourseListDto(Integer id, String title, String description, Float price, UserEnum.StatusCourse status) {
        this.id = id;
        this.title = title;
        this.description = description;
        this.price = price;
        this.status = status;
    }
}
