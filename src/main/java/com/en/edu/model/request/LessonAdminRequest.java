package com.en.edu.model.request;

import lombok.Data;

import java.util.List;

@Data
public class LessonAdminRequest {

    private Integer sectionId;

    private List<LessonRequest> lessonRequestList;

}
