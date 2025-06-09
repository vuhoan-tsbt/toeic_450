package com.en.edu.service;

import com.en.edu.model.request.LessonAdminRequest;
import com.en.edu.model.response.ListIdResponse;
import com.en.edu.repository.LessonRepository;
import com.en.edu.repository.SectionRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class LessonService {

    private final LessonRepository lessonRepository;
    private final SectionRepository sectionRepository;
    public ListIdResponse createLesson(LessonAdminRequest request) {
        ListIdResponse idResponse = new ListIdResponse();
        return idResponse;
    }
}
