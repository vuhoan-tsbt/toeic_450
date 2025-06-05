package com.en.edu.controller;

import com.en.edu.model.APIResponse;
import com.en.edu.model.request.CreateAndUpdateSectionRequest;
import com.en.edu.service.SectionService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/section")
@RequiredArgsConstructor
@Tag(name = "SectionController")
public class SectionController {

    private final SectionService sectionService;
    private final String GET_LIST_SECTION = "/get-list";
    private final String EDIT_SECTION = "/edit";
    private final String DELETE_SECTION = "/delete";

    @Operation(summary = "get list section")
    @GetMapping(GET_LIST_SECTION)
    public APIResponse<?> getListSections(@RequestParam(required = false) String sectionName,
                                          @RequestParam(required = false) Integer page,
                                          @RequestParam(required = false) Integer limit) {
        return APIResponse.okStatus(sectionService.getListService(sectionName, page, limit));
    }

    @Operation(summary = "insert or update list section")
    @PostMapping(EDIT_SECTION)
    public APIResponse<?> editSection(@RequestBody CreateAndUpdateSectionRequest editSectionRequests) {
        return APIResponse.okStatus(sectionService.editSectionEndpoint(editSectionRequests));
    }
}
