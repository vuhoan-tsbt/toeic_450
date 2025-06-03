package com.en.edu.controller;

import com.en.edu.model.APIResponse;
import com.en.edu.service.SectionService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/section")
@RequiredArgsConstructor
public class SectionController {

    private final SectionService sectionService;
    private final String GET_LIST_SECTION = "/get-list";

    @GetMapping(GET_LIST_SECTION)
    public APIResponse<?> getListSections(@RequestParam(required = false) String sectionName,
                                          @RequestParam(required = false) Integer page,
                                          @RequestParam(required = false) Integer limit) {
        return APIResponse.okStatus(sectionService.getListService(sectionName, page, limit));
    }
}
