package com.en.edu.controller;

import com.en.edu.model.APIResponse;
import com.en.edu.model.request.LessonAdminRequest;
import com.en.edu.service.LessonService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;


@RestController
@RequestMapping("api/v1/lesson")
@RequiredArgsConstructor
public class LessonController {

    private final LessonService lessonService;

    private final String GET_LIST_LESSON = "/create";

    @PostMapping( GET_LIST_LESSON)
    public APIResponse<?> getListLesson(@ModelAttribute LessonAdminRequest request){
        return APIResponse.okStatus(lessonService.createLesson(request));
    }
}
