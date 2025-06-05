package com.en.edu.model.request;

import lombok.Data;

import java.util.List;

@Data
public class CreateAndUpdateSectionRequest {

    private Integer courseId;

    List<EditSectionRequest> editSectionRequests;

}
