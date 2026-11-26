import 'package:flutter/material.dart';

import '../config/product_identity.dart';
import 'design_tokens.dart';

/// A temporary, replaceable generic security mark for development builds.
class AppMark extends StatelessWidget {
  const AppMark({this.size = 48, super.key});

  final double size;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: '${ProductIdentity.displayName} application mark',
      image: true,
      child: ExcludeSemantics(
        child: Container(
          width: size,
          height: size,
          decoration: BoxDecoration(
            color: AppColors.surfaceRaised,
            borderRadius: BorderRadius.circular(size / 3),
            border: Border.all(color: AppColors.action),
            boxShadow: MediaQuery.maybeOf(context)?.disableAnimations ?? false
                ? null
                : [
                    BoxShadow(
                      color: AppColors.action.withValues(alpha: 0.16),
                      blurRadius: size * 0.38,
                    ),
                  ],
          ),
          child: Stack(
            alignment: Alignment.center,
            children: [
              Icon(
                Icons.shield_outlined,
                color: AppColors.action,
                size: size * 0.62,
              ),
              Positioned(
                right: size * 0.14,
                bottom: size * 0.14,
                child: Icon(
                  Icons.search,
                  color: AppColors.caution,
                  size: size * 0.33,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
