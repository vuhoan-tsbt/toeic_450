package com.en.edu.service;

import com.en.edu.entity.CourseEntity;
import com.en.edu.exception.MessageCode;
import com.en.edu.exception.ServiceApiException;
import com.en.edu.model.PageInfo;
import com.en.edu.model.dto.CourseListDto;
import com.en.edu.model.request.CourseRequest;
import com.en.edu.model.response.IdResponse;
import com.en.edu.repository.CourseRepository;
import com.en.edu.utils.PageUtils;
import com.en.edu.utils.StringRanDom;
import com.en.edu.utils.UserEnum;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class CourseService extends BaseService{

    private final CourseRepository courseRepository;

    public PageInfo<CourseListDto> getListCourse(String title, String status, Integer page, Integer limit) {
        Pageable pageable = this.buildPageRequest(page, limit);
        Page<CourseListDto> listDtoPage = courseRepository.getListCourse(StringRanDom.isNullOrEmpty(title) ? null : title.trim(), status, pageable);
        return PageUtils.pagingResponse(listDtoPage);
    }


    @Transactional(rollbackFor = Exception.class)
    public IdResponse editCourse(CourseRequest courseRequest) {
        CourseEntity courseEntity;
        if (StringRanDom.isNullOrEmpty(courseRequest.getId())) {
            CourseEntity course = courseRepository.getByTitle(courseRequest.getTitle());
            if (course != null) {
                throw  new ServiceApiException(MessageCode.ERRORS_NAME_COURSE.getCode(), MessageCode.ERRORS_NAME_COURSE.getDisplay());
            }
            courseEntity = new CourseEntity();
            courseEntity.setTitle(courseRequest.getTitle());
            courseEntity.setDescription(courseRequest.getDescription());
            courseEntity.setPrice(courseRequest.getPrice());
            courseEntity.setStatus(UserEnum.StatusCourse.ACTIVE);
        } else  {
            courseEntity = courseRepository.getByIdCourse(courseRequest.getId()).orElseThrow(() ->
                    new ServiceApiException(MessageCode.ERRORS_COMMON_001.getCode(), MessageCode.ERRORS_COMMON_001.getDisplay()));
            courseEntity.setTitle(courseRequest.getTitle());
            courseEntity.setDescription(courseRequest.getDescription());
            courseEntity.setPrice(courseRequest.getPrice());
        }
        courseRepository.save(courseEntity);

        return new IdResponse(courseEntity.getId());
    }

    @Transactional(rollbackFor = Exception.class)
    public IdResponse deleteCourse(Integer id) {
        CourseEntity courseEntity = courseRepository.getByIdCourse(id).orElseThrow(() ->
                new ServiceApiException(MessageCode.ERRORS_COMMON_001.getCode(), MessageCode.ERRORS_COMMON_001.getDisplay()));
        courseEntity.setIsDeleted(1);
        courseRepository.save(courseEntity);

        return new IdResponse(courseEntity.getId());
    }
}
