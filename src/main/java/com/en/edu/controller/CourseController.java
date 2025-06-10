package com.en.edu.controller;

import com.en.edu.model.APIResponse;
import com.en.edu.model.request.CourseRequest;
import com.en.edu.service.CourseService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/course")
@RequiredArgsConstructor
@Tag(name = "CourseController")
public class CourseController {

    private final CourseService courseService;

    private final String GET_COURSE_ENDPOINT = "/get";

    private final String EDIT_COURSE_ENDPOINT = "/edit";

    private final String DELETE_COURSE = "/delete";

    @Operation(summary = "get list course")
    @GetMapping(GET_COURSE_ENDPOINT)
    public APIResponse<?> getListCourse(@RequestParam(required = false) String title,
                                        @RequestParam(required = false) String status,
                                        @RequestParam(required = false) Integer page,
                                        @RequestParam(required = false) Integer limit
                                        ) {
        return APIResponse.okStatus(courseService.getListCourse(title, status, page, limit));
    }
    @Operation(summary = "create or edit course")
    @PostMapping(EDIT_COURSE_ENDPOINT)
    public APIResponse<?> editCourse(@RequestBody CourseRequest  courseRequest) {
        return APIResponse.okStatus(courseService.editCourse(courseRequest));
    }

    @Operation(summary = "delete course")
    @DeleteMapping(DELETE_COURSE)
    public APIResponse<?> deleteCourse(@RequestParam Integer id){
        return APIResponse.okStatus(courseService.deleteCourse(id));
    }
}
