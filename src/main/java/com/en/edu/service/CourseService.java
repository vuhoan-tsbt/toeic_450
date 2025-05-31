package com.en.edu.service;

import com.en.edu.model.PageInfo;
import com.en.edu.model.dto.CourseListDto;
import com.en.edu.repository.CourseRepository;
import com.en.edu.utils.PageUtils;
import com.en.edu.utils.StringRanDom;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class CourseService extends BaseService{

    private final CourseRepository courseRepository;

    public PageInfo<CourseListDto> getListCourse(String title, String status, Integer page, Integer limit) {
        Pageable pageable = this.buildPageRequest(page, limit);
        Page<CourseListDto> listDtoPage = courseRepository.getListCourse(StringRanDom.isNullOrEmpty(title) ? null : title.trim(), status, pageable);
        return PageUtils.pagingResponse(listDtoPage);
    }
}
