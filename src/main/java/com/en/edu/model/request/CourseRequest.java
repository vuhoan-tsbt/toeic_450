package com.en.edu.model.request;

import lombok.Data;

@Data
public class CourseRequest {

    private Integer id;

    private String title;

    private String description;

    private Float price;
}
