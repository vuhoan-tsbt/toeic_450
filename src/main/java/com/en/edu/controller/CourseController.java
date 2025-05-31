package com.en.edu.controller;

import com.en.edu.model.APIResponse;
import com.en.edu.service.CourseService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/course")
@RequiredArgsConstructor
public class CourseController {

    private final CourseService courseService;

    private final String GET_COURSE_ENDPOINT = "/get";

    @GetMapping(GET_COURSE_ENDPOINT)
    public APIResponse<?> getListCourse(@RequestParam(required = false) String title,
                                        @RequestParam(required = false) String status,
                                        @RequestParam(required = false) Integer page,
                                        @RequestParam(required = false) Integer limit
                                        ) {
        return APIResponse.okStatus(courseService.getListCourse(title, status, page, limit));
    }
}
