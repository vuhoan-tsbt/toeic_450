package com.en.edu.controller;

import com.en.edu.model.APIResponse;
import com.en.edu.service.LessonService;
import lombok.Getter;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("api/v1/lesson")
@RequiredArgsConstructor
public class LessonController {

    private final LessonService lessonService;

    private final String GET_LIST_LESSON = "/get-list";

//    @Getter(GET_LIST_LESSON)
//    public APIResponse<?> getListLesson()
}
