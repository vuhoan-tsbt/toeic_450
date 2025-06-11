package com.en.edu.controller;

import com.en.edu.model.APIResponse;
import com.en.edu.model.request.LessonAdminRequest;
import com.en.edu.model.request.UpdateLessonRequest;
import com.en.edu.service.LessonService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;


@Tag(name = "LessonController")
@RestController
@RequestMapping("api/v1/lesson")
@RequiredArgsConstructor
public class LessonController {

    private final LessonService lessonService;

    private final String CREATE_LIST_LESSON = "/create";
    private final String GET_LIST_LESSON = "/get-list";
    private final String UPDATE_LESSON = "/update/{id}";
    private final String ID_LESSON = "/{id}";


    @Operation(summary = "api create list lesson")
    @PostMapping(CREATE_LIST_LESSON)
    public APIResponse<?> createListLesson(@RequestBody LessonAdminRequest request) {
        return APIResponse.okStatus(lessonService.createLesson(request));
    }

    @Operation(summary = "api get list lesson")
    @GetMapping(GET_LIST_LESSON)
    public APIResponse<?> getListLesson(@RequestParam(required = false) Integer page,
                                        @RequestParam(required = false) Integer limit,
                                        @RequestParam(required = false) String title) {
        return APIResponse.okStatus(lessonService.getListLesson(page, limit, title));
    }
    @Operation(summary = "api update list lesson")
    @PutMapping(UPDATE_LESSON)
    public APIResponse<?> updateLesson(@PathVariable Integer id, @RequestBody UpdateLessonRequest lessonRequest) {
        return APIResponse.okStatus(lessonService.updateLesson(id, lessonRequest));
    }
}
